"""Rebuild in a fresh directory with the original ACS workbench environment."""
from dataclasses import asdict
from datetime import datetime, timezone
from math import isclose
from pathlib import Path
import shutil
import subprocess

from carrier import HERE, make
from checks import EPSILON_MM3, inspect
from model import Design, shell
from verify import (BRepMesh_IncrementalMesh, StlAPI_Writer, ensure, mesh_check,
                    size, step, valid)
import review
import run

ROOT = HERE.parents[1]


def exchange(name, shape, folder):
    vol = valid(shape)
    bounds = size(shape)
    restored = step([shape],folder/(name+".step"))
    readback = valid(restored)
    ensure(isclose(vol,readback,rel_tol=1e-5),f"{name} STEP volume changed")
    ensure(max(abs(a-b) for a,b in zip(bounds,size(restored)))<.0001,
           f"{name} STEP moved")
    ensure(BRepMesh_IncrementalMesh(shape,.01,False,.12,False).IsDone(),
           f"{name} tessellation failed")
    stl = StlAPI_Writer()
    stl.ASCIIMode = False
    file = folder/(name+".stl")
    ensure(stl.Write(shape,str(file)),f"{name} STL export failed")
    return dict(volume_mm3=vol, step_mm3=readback, bounds_mm=bounds,
                **mesh_check(file,bounds,vol))


def render(folder):
    from PIL import Image, ImageStat
    args = [str(run.blender()),"-b","--factory-startup","--disable-autoexec","-t","6",
            "--python-exit-code","1","--python",str(HERE/"render.py"),"--",str(folder)]
    result = subprocess.run(args,cwd=folder,stdout=subprocess.PIPE,stderr=subprocess.STDOUT)
    log = result.stdout.decode(errors="replace").replace(str(folder),".").replace(str(ROOT),"<repo>")
    (folder/"render.log").write_text(log,encoding="utf-8")
    ensure(result.returncode==0 and "Framed 13 source meshes" in log,log[-1000:])
    with Image.open(folder/"Twin.png") as image:
        ensure(image.size==(1320,912) and max(ImageStat.Stat(image).stddev)>5,
               "Missing or blank render")
        ensure("File" not in image.info,"Remove scene paths")


def build(folder):
    folder.mkdir(parents=True)
    print("Run",folder,flush=True)
    env = run.doctor(True)
    profile,boards,control,parts = make()
    configs = [Design(pitch=v) for v in (40,50)]
    shells = {p.pitch:shell(p) for p in configs}
    objects = {**parts, "shell":shells[40], "shell-50":shells[50], "control":control}
    exported = {name:exchange(name,shape,folder) for name,shape in objects.items()}
    assemblies = {}
    for pitch,bay in shells.items():
        placed = [*parts.values(),bay]
        assembly = step(placed,folder/f"Twin-{pitch}.step")
        vol = valid(assembly,len(placed))
        ensure(isclose(vol,sum(valid(p) for p in placed),rel_tol=1e-5),
               "Assembly volume mismatch")
        assemblies[pitch] = dict(solids=len(placed),volume_mm3=vol)
    print("Checking both bays",flush=True)
    tests = inspect(boards,control,parts,shells)
    passed = sum(t["passed"] for t in tests)
    report = dict(profile=profile, bays=[asdict(p) for p in configs],environment=env,
                  scope="Rigid nominal reference geometry. No physical fit or power qualification.",
                  parts=exported,assemblies=assemblies,overlap_threshold_mm3=EPSILON_MM3,
                  passed=passed,count=len(tests),probes=tests)
    run.dump(folder/"checks.json",report)
    ensure(passed==len(tests)==680,"Check failed or test count changed. See checks.json")
    review.build(folder,folder/"Twin.html")
    if shutil.which("node"):
        env["node"] = subprocess.check_output(["node","--version"],text=True).strip()
        proc = subprocess.run(["node",str(HERE/"test-viewer.cjs"),str(folder/"Twin.html")],
                              capture_output=True,text=True)
        (folder/"viewer.log").write_text(proc.stdout+proc.stderr,encoding="utf-8")
        proc.check_returncode()
        run.dump(folder/"checks.json",report)
    render(folder)
    source = folder/"source"/"engineering"/HERE.name
    source.mkdir(parents=True)
    for name in ["build.py","checks.py","carrier.py","pi4b.json","review.py","review.html",
                 "render.py","test-viewer.cjs"]:
        shutil.copyfile(HERE/name,source/name)
    run.pack(folder)
    print(f"PASS {passed} checks, {len(exported)} part exchanges and two assemblies",flush=True)


if __name__=="__main__":
    stamp = datetime.now(timezone.utc).strftime("%Y%m%d-%H%M%S-%fZ")
    build(ROOT/".work"/"runs"/f"twin-{stamp}")
