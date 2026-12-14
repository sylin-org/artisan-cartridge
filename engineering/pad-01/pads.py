"""F1 cap comparison. Start from the checked Line kit. Dimensions in mm."""
import json
from pathlib import Path
import shutil
import subprocess
import sys
from datetime import datetime, timezone
from zipfile import ZipFile

HERE=Path(__file__).resolve().parent
ENG=HERE.parent
ROOT=ENG.parent
LINE=ENG/"line-01"
sys.path.insert(0,str(LINE))
from form import a
from make import exchange
from verify import ensure, valid, read_step, step
from OCP.gp import gp_Pnt
from OCP.BRepBuilderAPI import BRepBuilderAPI_MakeVertex,BRepBuilderAPI_MakePolygon
from OCP.BRepExtrema import BRepExtrema_DistShapeShape
from OCP.BRepOffsetAPI import BRepOffsetAPI_ThruSections
import run

SAMPLES=[("31",31,0),("19flat",19,0),("19",19,.8),("13",13,.8)]
SIDES=((-1,"left"),(1,"right"))
EPS=1.e-5


def bevel(s,start,b):
    cut=BRepOffsetAPI_ThruSections(True,True)
    for x in (108.7,109.8):
        d=x-(109.5-b)
        wire=BRepBuilderAPI_MakePolygon()
        for z,u in [(14.6-d,start-.4-d),(14.6-d,37.4+d),
                    (27.4+d,37.4+d),(27.4+d,start-.4-d)]:
            wire.Add(gp_Pnt(s*x,-40.4+.55*z+u,z))
        wire.Close()
        cut.AddWire(wire.Wire())
    cut.Build()
    ensure(cut.IsDone(),"Opening bevel")
    return cut.Shape()


def design(nose,s,length,b):
    # u is measured along Y from the sloping face. Trim only the forward end.
    start=37-length
    def face(*v): return a.face(s,*v)
    cap=a.combine(nose,a.box(-120 if s>0 else -98,-100,-2,218,200,50),True)
    cap=a.combine(cap,face(104.2,111,14.6,27.4,start-.4,37.4),True)
    # Tunnel the stem under the 2.2 mm rear border of the opening.
    cap=a.combine(cap,face(100.4,105.4,17.2,22.8,start-.4,42),True)
    if b:
        cap=a.combine(cap,bevel(s,start,b),True)
    outline=[(102.8,-2),(105,-2),(105,28),(107,28),(107,29),(105,33),(102.8,33)]
    hook=a.prism([(s*x,y) for x,y in outline],17.6,4.8,xy=True)
    hook=a.combine(hook,face(102.8,108.9,17.6,22.4,start,37))
    hook=a.combine(hook,face(106.6,108.9,15,27,start,37))
    for y in range(start+3,35,3):
        hook=a.combine(hook,face(108.8,109.45,16.5,25.5,y,y+1.1))
    return cap,hook


def clearance(cap,hook,length,s):
    # Follow one real crest as Z changes, keeping u constant. The sphere
    # stays tangent to the translated rib at every press position.
    center=37-length/2+.05
    def distance(solid,y,z,x=116.45):
        pt=BRepBuilderAPI_MakeVertex(gp_Pnt(s*x,y,z)).Vertex()
        q=BRepExtrema_DistShapeShape(pt,solid)
        ensure(q.IsDone(),"Gauge distance")
        return q.Value()-9
    def gap(dy,dz):return distance(cap,-40.4+.55*(21+dz)+center+dy,21+dz)
    # Find rim contact at full press. This is a rim clearance envelope,
    # independent of whether a rib happens to be directly beneath the center.
    def limit(dy,dz):
        low,high=0.,4. if dz else length/2
        ensure(gap(0,0)>0 and gap(dy*high,dz*high)<0,"Rim not bracketed")
        for _ in range(12):
            m=(low+high)*.5
            if gap(dy*m,dz*m)<0:high=m
            else:low=m
        return round(low,2)
    for dy,dz in ((0,0),(-3,0),(3,0),(0,1),(0,-1)):
        z=21+dz
        y=-40.4+.55*z+center+dy
        ensure(abs(distance(hook,y,z,118.45))<1e-5,"Expected rib contact")
    return dict(center_y_mm=round(center-28.85,2),center_margin_mm=round(gap(0,0),3),
                toward_front_mm=limit(-1,0),toward_rear_mm=limit(1,0),
                down_on_rake_mm=limit(0,-1),up_on_rake_mm=limit(0,1),
                adjacent_ribs_clear=all(gap(t,0)>0 for t in (-3,3)),
                one_mm_vertical_clear=all(gap(0,t)>0 for t in (-1,1)))


def test(s,cap,hook,wall,length):
    gauge=clearance(cap,hook,length,s)
    def shifted(t):return a.move(hook,x=-s*t)
    for i in range(9):
        h=shifted(i/4)
        ensure(a.overlap(h,cap)<EPS and a.overlap(h,wall)<EPS,"Press blocked")
    for t in range(0,37,2):
        ensure(a.overlap(a.move(shifted(2),y=-t),wall)<EPS,"Hook snags during release")
    hits=[a.overlap(a.move(shifted(d),y=-1),wall) for d in (0,1.5)]
    stop=a.overlap(shifted(2.5),cap)
    ensure(min(*hits,stop)>EPS,"Retention or overtravel failure")
    return dict(gauge=gauge,press_samples=9,extraction_samples=19,
                pull_interference_mm3=[round(v,5) for v in hits],stop_mm3=round(stop,5))


def geometry(folder):
    folder.mkdir(parents=True)
    env=run.doctor(True)
    print(folder,flush=True)
    source=LINE/"ACS-kit.zip"
    run.verify_kit(source)
    with ZipFile(source) as z:
        for n in ("housing.step","leftCap.step","rightCap.step","leftHook.step","rightHook.step"):
            (folder/n).write_bytes(z.read(n))
    wall=read_step(folder/"housing.step")
    nose=a.profiles.shape(a.P,"same")[0]
    results={}
    for key,length,b in SAMPLES:
        report=dict(length_mm=length,bevel_mm=b,ribs=(length-4)//3)
        for s,hand in SIDES:
            base=key=="31"
            cap,hook=([read_step(folder/(hand+n+".step")) for n in ("Cap","Hook")]
                      if base else design(nose,s,length,b))
            report[hand]={}
            for n,obj in [("Cap",cap),("Hook",hook)]:
                _,report[hand][n]=exchange(hand+n+key,obj,folder)
            report[hand]["test"]=test(s,cap,hook,wall,length)
            print(key,hand,report[hand]["test"],flush=True)
        results[key]=report
        run.dump(folder/"checks.json",dict(environment=env,cases=results))
    ensure(results["19"]["right"]["test"]["gauge"]["one_mm_vertical_clear"],"Bevel gain")
    ensure(not results["13"]["right"]["test"]["gauge"]["adjacent_ribs_clear"],"Compact control")
    print("PASS",len(results),"bilateral trials")


if __name__=="__main__":
    folder=ROOT/".work/runs"/datetime.now(timezone.utc).strftime("pad-%Y%m%d-%H%M%S-%fZ")
    geometry(folder)
    from publish import finish
    finish(folder)
