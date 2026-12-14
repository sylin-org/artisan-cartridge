"""Short, inert detent test from the same two actual tracks and ribbon."""
from OCP.BRepAlgoAPI import BRepAlgoAPI_Common
from OCP.BRepBuilderAPI import BRepBuilderAPI_Transform
from OCP.gp import gp_Trsf
from verify import read_step, valid, step, size, ensure, overlap
from make import exchange
import joiner
import run


def cutout(part,tool):
    op=BRepAlgoAPI_Common(part,tool)
    ensure(op.IsDone(),"Section failed")
    op.SimplifyResult()
    return op.Shape()


def upright(shape):
    # Keep each cut end flat on Z0 for separate slicing. Rear points up.
    x,y,_,_,_,z=size(shape)
    pose=gp_Trsf()
    pose.SetValues(1,0,0,-x, 0,0,-1,z, 0,1,0,-y)
    return BRepBuilderAPI_Transform(shape,pose,True).Shape()


def build(folder,a):
    root=folder/"coupon"
    root.mkdir(exist_ok=True)
    clip=a.box(101.75,188,-12.5,10,35,25)
    walls=[cutout(read_step(folder/(name+".step")),clip) for name in ("housing","lowerShell")]
    # Fuse the two neighbors at their nominal positions. Replace the distant
    # track end with one local shoulder at Y188, leaving the rear open.
    block=a.combine(a.combine(*walls),a.box(101.75,185,-12.5,6.25,3,25))
    beam=cutout(read_step(folder/"rightBaseRibbon.step"),clip)
    report={}
    for name,obj in (("Track",block),("RibbonTail",beam)):
        _,report[name]=exchange(name,upright(obj),root)
    valid(step([block,beam],root/"Seated.step"),2)
    ensure(overlap(block,beam)<1e-5,"Coupon at stop")
    ensure(overlap(block,a.move(beam,y=-.05))>1e-5,"No forward stop")
    ensure(overlap(block,a.move(beam,y=2))>1e-5,"No detent")
    ensure(overlap(block,a.move(beam,x=1,y=5))>1e-5,"No transverse restraint")
    fixed=a.combine(beam,a.move(joiner.spring(a,1,0),z=-40),True)
    travel=[0,.15,.5,.85,1,2,3,3.75,4,4.45,5,10,15,20,25,30,32,33]
    for y in travel:
        leaf=a.move(joiner.spring(a,1,joiner.lift(y)),z=-40)
        for part in (fixed,leaf):
            ensure(overlap(block,a.move(part,y=y))<1e-5,f"Coupon at {y}")
    report.update(travel_mm=travel,stop_test=True,transverse_test=True,rigid_leaf_blocked=True)
    run.dump(root/"checks.json",report)
    print("PASS coupon",len(travel),"poses and three negative controls")
