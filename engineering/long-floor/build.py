"""Build the two lengths, two heights, exact section review and archive."""
from datetime import datetime, timezone
from pathlib import Path
import json
import math
import shutil
import subprocess

from study import HERE, ROOT, check, gauges, section
from model import Design, shell
from verify import (BRepMesh_IncrementalMesh, StlAPI_Writer, ensure, mesh_check,
                    size, step, valid)
import run
from plot import plot


def export(shape, name, folder):
    volume = valid(shape)
    bounds = size(shape)
    restored = step([shape],folder/f"{name}.step")
    observed = valid(restored)
    ensure(math.isclose(volume,observed,rel_tol=1e-5),name+" STEP volume")
    ensure(max(abs(a-b) for a,b in zip(bounds,size(restored)))<.0001,name+" STEP location")
    ensure(BRepMesh_IncrementalMesh(shape,.02,False,.12,False).IsDone(),name+" mesh")
    writer = StlAPI_Writer()
    writer.ASCIIMode = False
    path = folder/f"{name}.stl"
    ensure(writer.Write(shape,str(path)),name+" STL")
    report = dict(volume_mm3=volume,readback_mm3=observed,bounds_mm=bounds,
                  **mesh_check(path,bounds,volume))
    return report,section(restored)


def build(folder):
    folder.mkdir(parents=True)
    print("Output",folder,flush=True)
    data, parts, profiles, runs = {}, {}, {}, {}
    env = run.doctor(False)
    total = passed = 0
    for pitch in (40,50):
        p = Design(pitch=pitch)
        housing = shell(p)
        data[pitch] = {}
        for length in (202,216):
            s = dict(shell=housing,**gauges(p,length))
            paths = {}
            for key,shape in s.items():
                # No duplicate exports for identical geometries.
                suffix = (str(length) if key in ("floor","board","finger") else
                          "shared" if key=="plate" else str(pitch))
                name = key+"-"+suffix
                if name not in parts:
                    parts[name],profiles[name] = export(shape,name,folder)
                paths[key] = profiles[name]
            data[pitch][length] = paths
            tag = f"{pitch}-{length}"
            seated = [s[k] for k in ("shell","floor","board","plate","fascia","display","lower")]
            assembly = step(seated,folder/f"F1-{tag}.step")
            volume = valid(assembly,len(seated))
            ensure(math.isclose(sum(valid(obj) for obj in seated),volume,rel_tol=1e-5),tag)
            checks = check(p,length,s)
            total += len(checks)
            passed += sum(test["passed"] for test in checks)
            runs[tag] = dict(assembly_solids=len(seated),assembly_mm3=volume,
                             guide_lead_mm=220-length-22*5/pitch,
                             pack_gaps_y_mm={t:round(220-length+3-(-20+2.4+t+22*31.2/pitch),4)
                                             for t in (6,10)},tests=checks)
            print(tag,len(checks),"probes",flush=True)
    report = dict(environment=env,count=total,passed=passed,parts=parts,runs=runs,
                  overlap_threshold_mm3=1e-5,scope="Rigid centre gauges and sampled translations.")
    run.dump(folder/"checks.json",report)
    ensure(total==passed==860,"Review failed expectations in checks.json")
    template = (HERE/"section.html").read_text(encoding="utf8")
    ensure(template.count("__DATA__")==1,"section template")
    page = folder/"Grip.html"
    page.write_text(template.replace("__DATA__",json.dumps(data)),encoding="utf8",newline="\n")
    plot(data[40][216],folder/"Grip.png")
    if shutil.which("node"):
        result = subprocess.run(["node",str(HERE/"test.cjs"),str(page)],capture_output=True,text=True)
        (folder/"viewer.log").write_text(result.stdout+result.stderr,encoding="utf8")
        result.check_returncode()
    src = folder/"source"/"engineering"/HERE.name
    src.mkdir(parents=True)
    for name in ("study.py","build.py","plot.py","section.html","test.cjs"):
        shutil.copyfile(HERE/name,src/name)
    run.pack(folder)
    print("PASS",passed,"checks and",len(parts),"part exchanges")


if __name__=="__main__":
    stamp = datetime.now(timezone.utc).strftime("%Y%m%d-%H%M%S-%fZ")
    build(ROOT/".work"/"runs"/("grip-"+stamp))
