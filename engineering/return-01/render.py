"""Render the seated 40 mm shell and equal-projection nose from exported STL."""
from pathlib import Path
import sys

import bpy
from bpy_extras.object_utils import world_to_camera_view
from mathutils import Vector

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "workbench"))
from viewer import _mesh


def finish(name, rgb, roughness=.4, metal=.05, cap=False):
    mat = bpy.data.materials.new(name)
    mat.diffuse_color = (*rgb, 1)
    if mat.node_tree is None:
        mat.use_nodes = True
    nodes, links = mat.node_tree.nodes, mat.node_tree.links
    shader = nodes["Principled BSDF"]
    shader.inputs["Base Color"].default_value = (*rgb, 1)
    shader.inputs["Roughness"].default_value = roughness
    shader.inputs["Metallic"].default_value = metal
    if cap:
        # Color study on the continuous surface. No physical split or extra mesh.
        geometry = nodes.new("ShaderNodeNewGeometry")
        axis = nodes.new("ShaderNodeSeparateXYZ")
        mask = nodes.new("ShaderNodeMath")
        mask.operation = "GREATER_THAN"
        mask.inputs[1].default_value = 98.0
        color = nodes.new("ShaderNodeMixRGB")
        color.inputs[1].default_value = (*rgb, 1)
        color.inputs[2].default_value = (.78, .021, .009, 1)
        links.new(geometry.outputs["Position"], axis.inputs[0])
        links.new(axis.outputs["X"], mask.inputs[0])
        links.new(mask.outputs[0], color.inputs[0])
        links.new(color.outputs[0], shader.inputs["Base Color"])
    return mat


def place(scene, name, data, location=None, target=None):
    obj = bpy.data.objects.new(name, data)
    scene.collection.objects.link(obj)
    if location is not None:
        obj.location = location
        obj.rotation_euler = (Vector(target)-Vector(location)).to_track_quat("-Z","Y").to_euler()
    return obj


def surface(scene, name, vertices, faces, material):
    mesh = bpy.data.meshes.new(name)
    mesh.from_pydata(vertices, [], faces)
    mesh.update()
    if mesh.validate() or len(mesh.polygons) != len(faces):
        raise ValueError(f"{name} required mesh repair")
    mesh.materials.append(material)
    place(scene,name,mesh)


def frame(scene, points):
    # The low elevation keeps the lower return visible beneath the inclined face.
    cam = bpy.data.cameras.new("Front three-quarter")
    cam.type,cam.clip_end = "ORTHO",5000
    eye = Vector((355,-555,161))
    obj = place(scene,"Camera",cam,eye,(0,0,0))
    scene.camera = obj
    rotation = obj.rotation_euler.to_matrix()
    inv = rotation.transposed()
    x,y,z = zip(*(inv @ p for p in points))
    ratio = scene.render.resolution_x/scene.render.resolution_y
    cam.ortho_scale = 1.13 * max(max(x)-min(x),ratio*(max(y)-min(y)))
    center = Vector([(min(v)+max(v))/2 for v in (x,y,z)])
    center.y -= .009 * cam.ortho_scale
    obj.location = eye + rotation @ center
    bpy.context.view_layer.update()
    for point in points:
        pt = world_to_camera_view(scene,obj,point)
        if not (.035 < pt.x < .965 and .035 < pt.y < .965 and pt.z > 0):
            raise ValueError("Clipped assembly")


def render(folder):
    if not bpy.app.background or bpy.data.filepath:
        raise RuntimeError("Launch an empty Blender background process")
    bpy.ops.wm.read_factory_settings(use_empty=True)
    scene = bpy.context.scene
    scene.unit_settings.system = "METRIC"
    scene.unit_settings.scale_length = .001
    scene.unit_settings.length_unit = "MILLIMETERS"
    scene.render.engine = "CYCLES"
    scene.cycles.device = "CPU"
    scene.cycles.samples = 20
    scene.cycles.use_denoising = True
    scene.cycles.max_bounces = 4
    scene.view_settings.exposure = -.4
    scene.view_settings.look = "AgX - Medium High Contrast"
    scene.render.resolution_x = 1440
    scene.render.resolution_y = 710
    scene.render.resolution_percentage = 100
    scene.render.image_settings.file_format = "PNG"
    scene.render.image_settings.color_mode = "RGB"
    scene.render.use_stamp_filename = False
    scene.render.filepath = str(folder / "Nose.png")
    scene.world = bpy.data.worlds.new("Studio")
    scene.world.color = (.30,.32,.36)
    parts = {
        "shell-40": finish("Graphite",(.045,.051,.063),.42,.16),
        "skin-40-same": finish("Charcoal and vermilion",(.061,.066,.079),.36,.08,True),
        "floor": finish("Caddy",(.63,.037,.015),.46),
    }
    points = []
    for name,mat in parts.items():
        src = _mesh(folder / (name+".stl"))
        surface(scene,name,src["vertices"],src["faces"],mat)
        points.extend(Vector(p) for p in src["vertices"])
    frame(scene,points)
    z = min(p.z for p in points)-.01
    surface(scene,"Shadow receiver",[(-3000,-3000,z),(3000,-3000,z),
            (3000,3000,z),(-3000,3000,z)],[(0,1,2,3)],
            finish("Warm paper",(.56,.53,.50),.88,0))
    for name,loc,power,width,height,rgb in [
        ("Key",(-260,-255,380),3100000,355,240,(1,.965,.93)),
        ("Fill",(325,-90,230),1100000,310,330,(.89,.94,1)),
        ("Edge",(-130,345,220),2050000,370,85,(.92,.96,1)),
    ]:
        lamp = bpy.data.lights.new(name,"AREA")
        lamp.shape = "RECTANGLE"
        lamp.energy,lamp.size,lamp.size_y,lamp.color = power,width,height,rgb
        place(scene,name,lamp,loc,(0,75,15))
    print(f"Framed {len(parts)} source meshes and {len(points)} vertices")
    bpy.ops.render.render(write_still=True)


if __name__ == "__main__":
    render(Path(sys.argv[sys.argv.index("--")+1]).resolve())
