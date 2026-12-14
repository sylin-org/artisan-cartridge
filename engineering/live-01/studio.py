"""Build, reopen or export the F1 motion study in an isolated Blender process."""
import json
from pathlib import Path
import sys

import bpy
import numpy as np
from bpy_extras.object_utils import world_to_camera_view
from mathutils import Matrix, Vector

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "workbench"))
from viewer import _mesh


def require(test, message):
    if not test:
        raise RuntimeError(message)


def finish(name, color, roughness=.39, metal=.09):
    # scene.json uses sRGB. Blender materials use linear RGB.
    srgb = [c/255 for c in bytes.fromhex(color.removeprefix("#"))]
    rgba = tuple(c/12.92 if c < .04045 else ((c+.055)/1.055)**2.4 for c in srgb) + (1.,)
    mat = bpy.data.materials.new(name)
    mat.diffuse_color = rgba
    if mat.node_tree is None:
        mat.use_nodes = True
    shader = mat.node_tree.nodes["Principled BSDF"]
    shader.inputs["Base Color"].default_value = rgba
    shader.inputs["Roughness"].default_value = roughness
    shader.inputs["Metallic"].default_value = metal
    return mat


def place(collection, name, data=None):
    obj = bpy.data.objects.new(name, data)
    collection.objects.link(obj)
    return obj


def aim(obj, location, target):
    obj.location = location
    obj.rotation_euler = (Vector(target)-Vector(location)).to_track_quat("-Z","Y").to_euler()


def linear(obj):
    # Blender 5.2 can ignore the UI interpolation preference on Python inserts.
    for layer in obj.animation_data.action.layers:
        for strip in layer.strips:
            for bag in strip.channelbags:
                for curve in bag.fcurves:
                    for key in curve.keyframe_points:
                        key.interpolation = "LINEAR"
                    curve.update()


def assembly(scene, manifest, sources):
    product = bpy.data.collections.new("01   F1   /   mm")
    scene.collection.children.link(product)
    groups, finishes = {}, {}
    for p in manifest["parts"]:
        group = p["group"]
        if group not in groups:
            parent = groups[group] = place(product, "Motion " + group)
            parent.empty_display_size = 12
            for pose in manifest["poses"]:
                parent.location = pose["offsets"][group]
                parent.keyframe_insert(data_path="location", frame=pose["frame"])
            linear(parent)
        src = sources[p["name"]]
        mesh = bpy.data.meshes.new(p["name"] + " - mm")
        mesh.from_pydata(src["vertices"], [], src["faces"])
        mesh.update()
        require(not mesh.validate(), p["name"]+" would need mesh repair")
        obj = place(product,p["name"],mesh)
        obj.parent = groups[group]
        obj["Source STL"] = p["file"]
        kind = p["name"].lower()
        nickel = any(s in kind for s in ("usb","lan","socket"))
        key = (p["color"],nickel)
        if key not in finishes:
            finishes[key] = finish(p["color"],p["color"],.28,.7) if nickel else finish(p["color"],p["color"])
        mesh.materials.append(finishes[key])
    return product, groups


def studio(scene, manifest, product):
    rig = bpy.data.collections.new("02   Studio")
    scene.collection.children.link(rig)
    data = bpy.data.cameras.new("Service view")
    data.type, data.clip_end = "ORTHO", 5000
    cam = scene.camera = place(rig,"Camera",data)
    eye = Vector((330,-690,415))
    aim(cam,eye,(0,0,0))
    rot = cam.rotation_euler.to_matrix()
    inv = rot.transposed()
    aspect = scene.render.resolution_x / scene.render.resolution_y
    base = float("inf")
    # A fixed orientation with a linear pan and zoom keeps all intermediate
    # translations inside the frame when both endpoints are inside.
    for pose in manifest["poses"]:
        frame = pose["frame"]
        scene.frame_set(frame)
        scene.timeline_markers.new(pose["label"],frame=frame)
        points = [obj.matrix_world @ Vector(q) for obj in product.objects
                  if obj.type=="MESH" for q in obj.bound_box]
        base = min(base,min(pt.z for pt in points))
        x,y,z = zip(*(inv @ pt for pt in points))
        center = Vector([(min(v)+max(v))/2 for v in (x,y,z)])
        data.ortho_scale = 1.125*max(max(x)-min(x),aspect*(max(y)-min(y)))
        center.y -= .009*data.ortho_scale
        cam.location = eye+rot @ center
        cam.keyframe_insert(data_path="location",frame=frame)
        data.keyframe_insert(data_path="ortho_scale",frame=frame)
    linear(cam)
    linear(data)
    # Shadow receiver is the only non-product mesh. It stays out of the
    # interactive viewport and out of the optional glTF file.
    floor = bpy.data.meshes.new("Paper")
    floor.from_pydata([(u,v,base-.02) for u,v in
                       [(-3000,-3000),(3000,-3000),(3000,3000),(-3000,3000)]],
                      [],[(0,1,2,3)])
    floor.update()
    floor.materials.append(finish("Warm paper","#d5d2cc",.87,0))
    ground = place(rig,"Shadow receiver",floor)
    bpy.context.view_layer.update()
    ground.hide_set(True)
    for name,loc,watts,w,h,rgb in [
        ("Softbox",(-370,-320,510),5350000,500,320,(1,.963,.916)),
        ("Fill",(350,-260,260),2150000,370,390,(.88,.93,1)),
        ("Rim",(-115,390,310),3300000,490,140,(.92,.96,1))]:
        lamp = bpy.data.lights.new(name,"AREA")
        lamp.shape = "RECTANGLE"
        lamp.energy,lamp.size,lamp.size_y,lamp.color = watts,w,h,rgb
        aim(place(rig,name,lamp),loc,(-65,12,25))
    rig.hide_select = True
    for screen in bpy.data.screens:
        for area in screen.areas:
            for space in area.spaces:
                if space.type=="FILE_BROWSER" and space.params is not None:
                    space.params.directory = b'/'*max(2,len(space.params.directory))
                    space.params.directory = b'//'
            if area.type=="VIEW_3D":
                view = area.spaces.active
                view.clip_start,view.clip_end = .1,10000
                view.overlay.show_overlays = False
                view.shading.color_type = "MATERIAL"
                view.shading.show_cavity = True
                view.region_3d.view_perspective = "CAMERA"
                view.region_3d.view_camera_zoom = 9


def hero(manifest):
    return next(p["frame"] for p in manifest["poses"] if p["label"]=="Fully withdrawn")


def check(scene, manifest, sources):
    poses = manifest["poses"]
    require(scene.unit_settings.length_unit=="MILLIMETERS" and
            abs(scene.unit_settings.scale_length-.001)<1e-8,"Millimetre scale changed")
    require(scene.render.fps==manifest["fps"] and scene.frame_start==poses[0]["frame"]
            and scene.frame_end==poses[-1]["frame"],"Incorrect timeline")
    require({o.name for o in scene.objects if o.type=="MESH"}==set(sources)|{"Shadow receiver"},
            "Unexpected scene contents")
    for p in manifest["parts"]:
        obj = scene.objects[p["name"]]
        src = sources[p["name"]]
        require(obj.parent and obj.parent.name=="Motion "+p["group"],obj.name+" group")
        require(not obj.modifiers,obj.name+" modifiers")
        require(len(obj.data.polygons)==len(src["faces"]),obj.name+" triangles")
        indices = np.empty(len(obj.data.loops),dtype=np.int32)
        obj.data.loops.foreach_get("vertex_index",indices)
        require(np.array_equal(indices.reshape((-1,3)),src["faces"]),obj.name+" topology")
        vertices = np.empty(len(obj.data.vertices)*3,dtype=np.float32)
        obj.data.vertices.foreach_get("co",vertices)
        require(np.array_equal(vertices.reshape((-1,3)),src["vertices"]),obj.name+" vertices")
    for i,pose in enumerate(poses):
        following = poses[min(i+1,len(poses)-1)]
        for f in ([0,.5] if following!=pose else [0]):
            time = (1-f)*pose["frame"] + f*following["frame"]
            scene.frame_set(int(time),subframe=time-int(time))
            for p in manifest["parts"]:
                group = p["group"]
                obj = scene.objects[p["name"]]
                wanted = Vector(pose["offsets"][group]).lerp(Vector(following["offsets"][group]),f)
                expected = Matrix.Translation(wanted)
                require(np.allclose(obj.matrix_world,expected,rtol=0,atol=.0003),
                        f"{obj.name} pose at {time}")
                for q in obj.bound_box:
                    v = world_to_camera_view(scene,scene.camera,obj.matrix_world @ Vector(q))
                    require(0<v.x<1 and 0<v.y<1 and v.z>0, f"{obj.name} clipped at {time}")
    scene.frame_set(hero(manifest))
    print(f"PASS   {len(sources)} meshes, {len(poses)} poses and {len(poses)-1} midpoints, "
          "camera, units and source vertices")


def glb(folder, scene, product, groups, manifest, sources):
    # The .blend has already been saved. Convert mm to glTF metres exactly
    # once, on a temporary root common to all motion parents.
    file = folder/"Live.glb"
    scene.frame_set(scene.frame_start)
    root = place(product,"Millimetres")
    root.scale = (.001,)*3
    for group in groups.values():
        group.parent = root
    bpy.context.view_layer.update()
    bpy.ops.object.select_all(action="DESELECT")
    for obj in product.objects:
        obj.select_set(True)
    bpy.context.view_layer.objects.active = root
    result = bpy.ops.export_scene.gltf(filepath=str(file), export_format="GLB",
             use_selection=True,export_animations=True,export_animation_mode="SCENE",
             export_anim_scene_split_object=False,export_anim_slide_to_zero=True,
             export_frame_range=True,export_force_sampling=True,export_frame_step=1)
    require("FINISHED" in result,"glTF export failed")
    bpy.ops.wm.read_factory_settings(use_empty=True)
    scene = bpy.context.scene
    scene.render.fps = manifest["fps"]
    bpy.ops.import_scene.gltf(filepath=str(file))
    meshes = {o.name:o for o in scene.objects if o.type=="MESH"}
    require(set(meshes)==set(sources),"glTF mesh names changed")
    bounds = {}
    for name,obj in meshes.items():
        require(len(obj.data.polygons)==len(sources[name]["faces"]),name+" glTF triangles")
        pts = np.asarray(sources[name]["vertices"])
        bounds[name] = np.array([pts.min(axis=0),pts.max(axis=0)])
    actions = [a.frame_range for a in bpy.data.actions]
    require(len(actions)==1,"Expected one synchronized glTF animation")
    origin = min(pair[0] for pair in actions)
    for pose in manifest["poses"]:
        frame = origin+pose["frame"]-manifest["poses"][0]["frame"]
        scene.frame_set(round(frame))
        for p in manifest["parts"]:
            obj = meshes[p["name"]]
            pts = np.array([obj.matrix_world @ Vector(q) for q in obj.bound_box])*1000
            placed = np.array([pts.min(axis=0),pts.max(axis=0)])
            expected = bounds[obj.name]+pose["offsets"][p["group"]]
            require(np.allclose(placed,expected,rtol=0,atol=.01),f"glTF {obj.name} at {frame}")
    print(f"PASS   Live.glb reopened with {len(meshes)} meshes and all pose bounds in metres")


def main(args):
    require(bpy.app.background,"Run in a new background Blender process")
    folder = Path(args[0]).resolve()
    blend = folder/"Live.blend"
    manifest = json.loads((folder/"scene.json").read_text(encoding="utf-8"))
    sources = {p["name"]:_mesh(folder/p["file"]) for p in manifest["parts"]}
    require(len(sources)==len(manifest["parts"]),"Duplicate names in assembly")
    if "--check" in args:
        require(Path(bpy.data.filepath).resolve()==blend,"Wrong review file")
        check(bpy.context.scene,manifest,sources)
        return
    require(not bpy.data.filepath,"Start with --factory-startup")
    bpy.ops.wm.read_factory_settings(use_empty=True)
    prefs = bpy.context.preferences
    prefs.filepaths.save_version = 0
    prefs.filepaths.file_preview_type = "NONE"
    scene = bpy.context.scene
    scene.unit_settings.system = "METRIC"
    scene.unit_settings.scale_length = .001
    scene.unit_settings.length_unit = "MILLIMETERS"
    scene.frame_start = manifest["poses"][0]["frame"]
    scene.frame_end = manifest["poses"][-1]["frame"]
    scene.render.fps = manifest["fps"]
    scene.render.engine = "CYCLES"
    scene.cycles.device = "CPU"
    scene.cycles.use_denoising = True
    scene.cycles.samples = 16
    scene.cycles.max_bounces = 4
    scene.view_settings.exposure = -.45
    scene.view_settings.look = "AgX - Medium High Contrast"
    scene.world = bpy.data.worlds.new("Soft neutral")
    scene.world.color = (.32,.34,.37)
    scene.render.resolution_x,scene.render.resolution_y = 1440,960
    scene.render.resolution_percentage = 100
    scene.render.image_settings.file_format = "PNG"
    scene.render.image_settings.color_mode = "RGB"
    scene.render.use_stamp_filename = False
    scene.render.filepath = "//Live.png"
    product, groups = assembly(scene,manifest,sources)
    studio(scene,manifest,product)
    check(scene,manifest,sources)
    bpy.ops.wm.save_as_mainfile(filepath=str(blend),compress=False)
    bpy.ops.render.render(write_still=True)
    if "--glb" in args:
        glb(folder,scene,product,groups,manifest,sources)


if __name__=="__main__":
    main(sys.argv[sys.argv.index("--")+1:])
