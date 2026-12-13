"""Build one dated comparison with portable review, exact CAD and test data."""
from datetime import datetime, timezone
import json
import math
import shutil
import subprocess

from front import DEPTHS, HERE, PREVIOUS, Design, gaps, gauges, model, plan, route, shell, test
from figure import draw
from study import section
from verify import (BRepMesh_IncrementalMesh, StlAPI_Writer, ensure, mesh_check,
                    size, step, valid)
import run


def exchange(name, obj, folder):
    vol = valid(obj)
    bounds = size(obj)
    restored = step([obj],folder/f"{name}.step")
    check = valid(restored)
    ensure(math.isclose(vol,check,rel_tol=1e-5),name+" volume changed")
    ensure(max(abs(a-b) for a,b in zip(bounds,size(restored)))<.0001,name+" moved")
    ensure(BRepMesh_IncrementalMesh(obj,.015,False,.1,False).IsDone(),name+" tessellation")
    writer = StlAPI_Writer()
    writer.ASCIIMode = False
    path = folder/f"{name}.stl"
    ensure(writer.Write(obj,str(path)),name+" mesh export")
    return restored,dict(volume_mm3=vol,step_mm3=check,bounds_mm=bounds,
                         **mesh_check(path,bounds,vol))


def build(folder):
    folder.mkdir(parents=True)
    print("Output",folder,flush=True)
    results, cases, cache, parts = {}, {}, {}, {}
    total = passed = 0
    env = run.doctor(False)
    wire = route()
    for h in (40,50):
        p = Design(pitch=h)
        base = gauges(p,216)
        bay = shell(p)
        for depth in DEPTHS:
            tag = f"{h}-{depth}"
            s = model(p,depth,base,wire,bay)
            side, top = {}, {}
            for key,obj in s.items():
                name = key+"-"+tag if key in ("skin","pack") else (
                    f"shell-{h}" if key=="shell" else key)
                if name not in parts:
                    restored,parts[name] = exchange(name,obj,folder)
                    cache[name] = (section(restored) if key!="plug" else None,
                                   plan(restored) if key!="floor" else None)
                sidecut,plancut = cache[name]
                if sidecut:
                    side[key] = sidecut
                if plancut:
                    top[key] = plancut
            a,b = gaps(p,depth)
            cases[tag] = dict(section=side,plan=top,boardGap=a,wireGap=b)
            probes = test(p,depth,s)
            total += len(probes)
            passed += sum(t["passed"] for t in probes)
            placed = [v for k,v in s.items() if k!="plug"]
            status = "clash" if min(a,b)<0 else "clear"
            assembly = step(placed,folder/f"{tag}-{status}.step")
            volume = valid(assembly,len(placed))
            ensure(math.isclose(volume,sum(valid(v) for v in placed),rel_tol=1e-5),tag)
            results[tag] = dict(board_gap_y_mm=a,wire_margin_normal_mm=b,
                                status=status,assembly_solids=len(placed),tests=probes)
            print(tag,status,len(probes),"probes",flush=True)
    run.dump(folder/"checks.json",dict(environment=env,parts=parts,cases=results,passed=passed,
             count=total,threshold_mm3=1e-5,scope="Inert clearance studies, disconnected service"))
    ensure(passed==total==960,"unexpected geometry, review checks.json")
    page = (HERE/"view.html").read_text(encoding="utf-8")
    ensure(page.count("__DATA__")==1,"viewer data missing")
    viewer = folder/"Fascia.html"
    viewer.write_text(page.replace("__DATA__",json.dumps(cases,allow_nan=False)),
                      encoding="utf8",newline="\n")
    draw(cases["40-36"],folder/"Fascia.png")
    if shutil.which("node"):
        r = subprocess.run(["node",str(HERE/"test.cjs"),str(viewer)],capture_output=True,text=True)
        (folder/"viewer.log").write_text(r.stdout+r.stderr,encoding="utf8")
        r.check_returncode()
    src = folder/"source"/"engineering"/HERE.name
    src.mkdir(parents=True)
    for name in ("front.py","make.py","figure.py","view.html","test.cjs"):
        shutil.copyfile(HERE/name,src/name)
    (src.parent/PREVIOUS.name).mkdir()
    shutil.copyfile(PREVIOUS/"study.py",src.parent/PREVIOUS.name/"study.py")
    run.pack(folder)
    print(f"PASS {total} probes and {len(parts)} part exchanges")


if __name__=="__main__":
    stamp = datetime.now(timezone.utc).strftime("%Y%m%d-%H%M%S-%fZ")
    build(HERE.parents[1]/".work"/"runs"/("nose-"+stamp))
