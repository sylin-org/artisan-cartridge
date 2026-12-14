"""Three views of the actual mechanism, using the inherited Blender studio."""
import sys
from pathlib import Path
import bpy
from mathutils import Vector

sys.path.insert(0,str(Path(__file__).resolve().parents[1]/"live-01"))
import studio as rig

base=rig.studio


def angled(scene,manifest,product):
    base(scene,manifest,product)
    cam=scene.camera
    data=cam.data
    cam.animation_data_clear()
    data.animation_data_clear()
    eye=Vector((487,-705,393))
    rig.aim(cam,eye,(0,0,0))
    rot=cam.rotation_euler.to_matrix()
    inv=rot.transposed()
    for pose in manifest["poses"]:
        frame=pose["frame"]
        scene.frame_set(frame)
        pts=[inv @ (obj.matrix_world @ Vector(q)) for obj in product.objects
             if obj.type=="MESH" for q in obj.bound_box]
        x,y,z=zip(*pts)
        center=Vector([(min(v)+max(v))*.5 for v in (x,y,z)])
        data.ortho_scale=1.115*max(max(x)-min(x),1.5*(max(y)-min(y)))
        center.y-=.009*data.ortho_scale
        cam.location=eye+rot@center
        cam.keyframe_insert(data_path="location",frame=frame)
        data.keyframe_insert(data_path="ortho_scale",frame=frame)
    rig.linear(cam)
    rig.linear(data)
    scene.cycles.samples=18


def views(folder,scene,product,groups,manifest,sources):
    # Product positions stay untouched. This detail camera lives only during
    # the still render and is excluded from the exported mechanism.
    # The upper joiner is seated, the lower key held down with zero slide.
    scene.frame_set(100)
    cam=scene.camera
    cam.animation_data_clear()
    cam.data.animation_data_clear()
    target=Vector((110,36,19.8))
    rig.aim(cam,target+Vector((640,-141,99)),target)
    cam.data.ortho_scale=131
    scene.render.filepath="//Detail.png"
    bpy.ops.render.render(write_still=True)
    scene.frame_set(1)
    target=Vector((47,-13,49))
    rig.aim(cam,target+Vector((280,-730,388)),target)
    cam.data.ortho_scale=176
    scene.render.filepath="//Bend.png"
    bpy.ops.render.render(write_still=True)
    glb(folder,scene,product,groups,manifest,sources)


glb=rig.glb
rig.glb=views
rig.hero=lambda manifest:1
rig.studio=angled
rig.main(sys.argv[sys.argv.index("--")+1:])
