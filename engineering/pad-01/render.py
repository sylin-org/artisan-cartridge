"""Use the saved F1 scene with its original lights and moving groups."""
import sys
from pathlib import Path
import json
import bpy
from mathutils import Vector

HERE=Path(__file__).resolve().parent
sys.path.insert(0,str(HERE.parent/"live-01"))
import studio

folder=Path(sys.argv[sys.argv.index("--")+1])
scene=bpy.context.scene
manifest=json.loads((folder/"scene.json").read_text(encoding="utf8"))
sources={p["name"]:studio._mesh(folder/p["file"]) for p in manifest["parts"]}
studio.hero=lambda manifest:1
if "--check" in sys.argv:
    studio.check(scene,manifest,sources)
    sys.exit(0)


def change(obj,data):
    material=obj.data.materials[0]
    mesh=bpy.data.meshes.new(obj.name+" • pad")
    mesh.from_pydata(data["vertices"],[],data["faces"])
    mesh.update()
    assert not mesh.validate()
    mesh.materials.append(material)
    obj.data=mesh


for name in ("rightCap","leftCap","rightHook","leftHook"):
    change(scene.objects[name],sources[name])
studio.check(scene,manifest,sources)
scene.render.filepath="//Pad19.png"
bpy.context.preferences.filepaths.save_version=0
bpy.ops.wm.save_as_mainfile(filepath=str(folder/"Pad19.blend"))
scene.cycles.samples=12
bpy.ops.render.render(write_still=True)

# Comparison fixture only. Duplicate the central shell and its fascia into
# the neighboring bays for a common true side elevation at the same scale.
for name in ("lower","upper"):
    for suffix in ("Blank","Shell","Floor"):
        scene.objects[name+suffix].hide_render=True
for z,key in [(40,"31"),(-40,"13")]:
    for p in manifest["parts"]:
        n=p["name"]
        if p["group"] not in ("left","right","nose") and n!="housing":
            continue
        source=scene.objects[n]
        copy=source.copy()
        scene.collection.objects.link(copy)
        copy.parent=None
        copy.matrix_world=source.matrix_world.copy()
        copy.location.z+=z
        if n.endswith(("Cap","Hook")):
            change(copy,studio._mesh(folder/(n+key+".stl")))

cam=scene.camera
cam.animation_data_clear()
cam.data.animation_data_clear()
target=Vector((110,26,20))
studio.aim(cam,target+Vector((680,-148,62)),target)
cam.data.ortho_scale=158
scene.render.resolution_x,scene.render.resolution_y=1440,1200
scene.render.filepath="//Pads.png"
scene.cycles.samples=18
bpy.ops.render.render(write_still=True)
