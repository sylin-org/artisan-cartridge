"""Render the exported TWIN caddy with the rear towards the camera."""
from pathlib import Path
import sys

import bpy
from bpy_extras.object_utils import world_to_camera_view
from mathutils import Vector

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "workbench"))
from viewer import _mesh


def material(label, rgb, roughness, metal=0):
    mat = bpy.data.materials.new(label)
    mat.diffuse_color = (*rgb, 1)
    if mat.node_tree is None:
        mat.use_nodes = True
    shader = mat.node_tree.nodes["Principled BSDF"]
    shader.inputs["Base Color"].default_value = (*rgb, 1)
    shader.inputs["Roughness"].default_value = roughness
    shader.inputs["Metallic"].default_value = metal
    return mat


def place(scene, name, data, position=None, target=None):
    obj = bpy.data.objects.new(name, data)
    scene.collection.objects.link(obj)
    if position is not None:
        obj.location = position
        obj.rotation_euler = (Vector(target) - Vector(position)).to_track_quat("-Z", "Y").to_euler()
    return obj


def mesh_object(scene, name, vertices, faces, mat):
    mesh = bpy.data.meshes.new(name)
    mesh.from_pydata(vertices, [], faces)
    mesh.update()
    if mesh.validate() or len(mesh.polygons) != len(faces):
        raise ValueError(f"{name} required mesh repair")
    mesh.materials.append(mat)
    return place(scene, name, mesh)


def frame(scene, points):
    # A rear view reverses left and right relative to the front grip.
    # Fit the actual vertices including the projecting grip and cable paths.
    data = bpy.data.cameras.new("Rear three-quarter")
    data.type = "ORTHO"
    data.clip_end = 5000
    eye = Vector((185, 520, 380))
    camera = place(scene, "Camera", data, eye, (0, 0, 0))
    scene.camera = camera
    rotation = camera.rotation_euler.to_matrix()
    inv = rotation.transposed()
    projected = [inv @ p for p in points]
    x, y, z = zip(*projected)
    ratio = scene.render.resolution_x / scene.render.resolution_y
    data.ortho_scale = 1.16 * max(max(x) - min(x), ratio * (max(y) - min(y)))
    center = Vector([(min(axis) + max(axis)) / 2 for axis in (x, y, z)])
    center.y -= data.ortho_scale * .008
    camera.location = eye + rotation @ center
    bpy.context.view_layer.update()
    for point in points:
        v = world_to_camera_view(scene, camera, point)
        if not (.04 < v.x < .96 and .04 < v.y < .96 and v.z > 0):
            raise ValueError("Assembly falls outside the camera frame")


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
    scene.cycles.samples = 16
    scene.cycles.use_denoising = True
    scene.view_settings.exposure = -.55
    scene.view_settings.look = 'AgX - Medium High Contrast'
    scene.cycles.max_bounces = 4
    scene.render.resolution_x = 1320
    scene.render.resolution_y = 912
    scene.render.resolution_percentage = 100
    scene.render.image_settings.file_format = "PNG"
    scene.render.image_settings.color_mode = "RGB"
    scene.render.use_stamp_filename = False
    scene.render.filepath = str(folder / "Twin.png")
    scene.world = bpy.data.worlds.new("Diffuse fill")
    scene.world.color = (.32, .34, .38)

    red = material("Vermilion", (.66, .036, .012), .40)
    pcb = material("Solder mask", (.009, .13, .088), .6)
    nickel = material("Connector shell", (.54, .60, .66), .26, .72)
    amber = material("Cable path", (.91, .34, .014), .43)
    parts = {"caddy": red}
    for bay in ("A", "B"):
        parts[f"{bay}-board"] = pcb
        parts[f"{bay}-lead"] = amber
        for port in ("lan", "usb2", "usb3", "power"):
            parts[f"{bay}-{port}"] = nickel

    points = []
    for name, mat in parts.items():
        source = _mesh(folder / f"{name}.stl")
        mesh_object(scene, name, source["vertices"], source["faces"], mat)
        points.extend(Vector(v) for v in source["vertices"])
    frame(scene, points)

    # The only studio surface is a shadow receiver below the lowest vertex.
    z = min(p.z for p in points) - .01
    mesh_object(scene, "Paper", [(-2000, -2000, z), (2000, -2000, z),
                (2000, 2000, z), (-2000, 2000, z)], [(0, 1, 2, 3)],
                material("Warm grey", (.63, .59, .54), .85))
    for name, loc, watts, diameter, rgb in [
        ("Key", (-200, 360, 360), 3250000, 280, (1, .96, .91)),
        ("Fill", (310, 130, 260), 1450000, 340, (.86, .93, 1)),
        ("Rim", (-250, -225, 255), 1800000, 190, (.95, .98, 1)),
    ]:
        light = bpy.data.lights.new(name, "AREA")
        light.energy, light.shape, light.size, light.color = watts, "DISK", diameter, rgb
        place(scene, name, light, loc, (0, 115, 12))
    print(f"Framed {len(parts)} source meshes and {len(points)} vertices")
    bpy.ops.render.render(write_still=True)


if __name__ == "__main__":
    render(Path(sys.argv[sys.argv.index("--") + 1]).resolve())
