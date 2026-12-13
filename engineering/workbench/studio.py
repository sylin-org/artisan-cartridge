"""Run only in a new background Blender process. No add-ons or input blend."""
from pathlib import Path
import json
import math
import sys

import bpy
from mathutils import Vector
from bpy_extras.object_utils import world_to_camera_view

ROOT = Path(__file__).resolve().parent
sys.path.insert(0, str(ROOT))
from viewer import PARTS, _mesh

if not bpy.app.background:
    raise RuntimeError("Use the ACS launcher in a separate background process")

out = Path(sys.argv[sys.argv.index("--")+1]).resolve()
report = json.loads((out/"checks.json").read_text(encoding="utf-8"))
scene = bpy.context.scene
poses = [(1, 0, 0, 0, "Seated"), (40, 86, 0, 0, "Grip"),
         (85, 230, 0, 0, "Floor clear"), (130, 230, 230, 0, "Ribbons clear"),
         (160, 230, 230, 35, "Separate")]
blend = out/"ACS-review.blend"


def require(ok, msg):
    if not ok:
        raise RuntimeError(msg)


def material(label, rgb, roughness):
    mat = bpy.data.materials.new(label)
    mat.diffuse_color = (*rgb, 1)
    if mat.node_tree is None:
        mat.use_nodes = True
    bsdf = mat.node_tree.nodes.get("Principled BSDF")
    bsdf.inputs["Base Color"].default_value = (*rgb, 1)
    bsdf.inputs["Roughness"].default_value = roughness
    return mat


def aim(obj, pos, target):
    obj.location = pos
    obj.rotation_euler = (Vector(target) - Vector(pos)).to_track_quat("-Z","Y").to_euler()


def placement(name, pose):
    _, draw, slide, up, _ = pose
    if name in ("left","right"):
        return (0, slide, 0)
    if name == "floor":
        return (0, -draw, 0)
    return (0, 0, up if name == "upper" else 0)


def check():
    require(abs(scene.unit_settings.scale_length-.001)<1e-8,"Scene units changed")
    for pose in poses:
        scene.frame_set(pose[0])
        bpy.context.view_layer.update()
        for name in PARTS:
            obj = scene.objects[name]
            spec = report["exchange"]["parts"][name]
            require(len(obj.data.polygons)==spec["triangles"], name+" triangles")
            require((obj.location-Vector(placement(name,pose))).length < .0001, name+" position")
            for point in obj.bound_box:
                xyz = obj.matrix_world @ Vector(point)
                v = world_to_camera_view(scene,scene.camera,xyz)
                require(0 < v.x < 1 and 0 < v.y < 1 and v.z > 0, name+" camera framing")
            target = spec["bounds_mm"]
            for i in range(3):
                lo = min(v[i] for v in obj.bound_box)
                hi = max(v[i] for v in obj.bound_box)
                require(max(abs(lo-target[i]),abs(hi-target[i+3]))<.05,name+" scale")
    scene.frame_set(40)


def build():
    # This process is launched with --factory-startup. Never edit a user's scene.
    require(not bpy.data.filepath,"An existing file is open")
    bpy.ops.wm.read_factory_settings(use_empty=True)
    global scene
    scene = bpy.context.scene
    scene.unit_settings.system = 'METRIC'
    scene.unit_settings.scale_length = .001
    scene.unit_settings.length_unit = 'MILLIMETERS'
    scene.frame_start = 1
    scene.frame_end = 160
    scene.render.fps = 24
    scene.render.engine = 'CYCLES'
    scene.cycles.device = 'CPU'
    scene.cycles.samples = 12
    scene.cycles.use_denoising = True
    scene.cycles.max_bounces = 4
    scene.render.resolution_x = 1280
    scene.render.resolution_y = 832
    scene.render.resolution_percentage = 100
    scene.render.image_settings.file_format = 'PNG'
    scene.render.use_stamp_filename = False
    scene.render.filepath = "//ACS-review.png"
    scene.world = bpy.data.worlds.new("Neutral")
    scene.world.color = (.38,.4,.43)
    items = bpy.data.collections.new("01   ACS   /   millimetres")
    rig = bpy.data.collections.new("02   Studio")
    scene.collection.children.link(items)
    scene.collection.children.link(rig)
    graphite = material("Graphite",(.055,.064,.079),.35)
    red = material("Vermilion",(.67,.038,.012),.32)
    amber = material("Burnt orange",(.92,.138,.018),.34)
    for name in PARTS:
        source = _mesh(out/(name+".stl"))
        mesh = bpy.data.meshes.new(name+" · STL (mm)")
        mesh.from_pydata(source["vertices"],[],source["faces"])
        mesh.update()
        require(not mesh.validate(),name+" required mesh repair")
        part = bpy.data.objects.new(name,mesh)
        items.objects.link(part)
        mesh.materials.append(red if name=="floor" else amber if name in ("left","right") else graphite)
        part["Source"] = name+".step"
        for pose in poses:
            part.location=placement(name,pose)
            part.keyframe_insert(data_path="location",frame=pose[0])
    # Studio floor only, leaving the underside of the sample unconstrained.
    back = bpy.data.meshes.new("Backdrop")
    back.from_pydata([(-2000,-2000,-1.23),(2000,-2000,-1.23),
                      (2000,2000,-1.23),(-2000,2000,-1.23)],[],[(0,1,2,3)])
    back.materials.append(material("Paper",(.60,.57,.53),.75))
    rig.objects.link(bpy.data.objects.new("Studio ground",back))
    for label,loc,watts,diameter in [
        ("Key",(-240,-220,410),3500000,360),
        ("Fill",(340,-130,215),1750000,300),
        ("Rim",(-70,400,315),3700000,220)]:
        light = bpy.data.lights.new(label,"AREA")
        light.energy,light.shape,light.size = watts,'DISK',diameter
        obj = bpy.data.objects.new(label,light)
        rig.objects.link(obj)
        aim(obj,loc,(0,95,45))
    cam = bpy.data.cameras.new("Product view")
    camera = bpy.data.objects.new("ACS",cam)
    rig.objects.link(camera)
    cam.type = 'ORTHO'
    cam.clip_end = 5000
    scene.camera=camera
    for pose in poses:
        frame,pull,slide,lift,label=pose
        scene.timeline_markers.new(label,frame=frame)
        target=Vector((0,(220-pull+slide)/2,report["design"]["pitch"]+lift/2))
        aim(camera,target+Vector((330,-515,205)),target)
        camera.keyframe_insert(data_path="location",frame=frame)
        cam.ortho_scale = (370,413,534,680,688)[poses.index(pose)]
        cam.keyframe_insert(data_path="ortho_scale",frame=frame)
    for screen in bpy.data.screens:
        for area in screen.areas:
            # Even a factory workspace can remember the local Documents directory.
            for space in area.spaces:
                if space.type == 'FILE_BROWSER' and space.params is not None:
                    space.params.directory = b'/' * max(2,len(space.params.directory))
                    space.params.directory = b'//'
            if area.type=='VIEW_3D':
                view = area.spaces.active
                view.clip_start,view.clip_end = .1,10000
                view.overlay.show_overlays=False
                view.shading.color_type='MATERIAL'
                view.shading.show_cavity=True
                view.region_3d.view_perspective='CAMERA'
                view.region_3d.view_camera_zoom=9
    rig.hide_select=True
    check()
    bpy.context.preferences.filepaths.save_version = 0
    bpy.context.preferences.filepaths.file_preview_type = 'NONE'
    bpy.ops.wm.save_as_mainfile(filepath=str(blend),compress=False)
    bpy.ops.render.render(write_still=True)


if "--check" in sys.argv:
    require(Path(bpy.data.filepath).resolve()==blend,"Wrong file")
    check()
    print("PASS   5 objects x 5 poses, camera, units and mesh bounds")
else:
    build()
