"""Reproduce the four front profiles and their inspection views."""
from datetime import datetime, timezone
import json
import math
import shutil
import subprocess

from profiles import (HERE, PREVIOUS, MODES, RISE, RETURN, Design, experiment,
                      front, gauges, shape, shell, section)
from make import exchange
from model import move
from verify import ensure, valid, step
import run


def geometry(folder):
    folder.mkdir(parents=True)
    print("Output",folder,flush=True)
    env = run.doctor(True)
    shared, parts, cases, results = {}, {}, {}, {}
    count = passed = 0
    wire = front.route()
    for h in (40,50):
        p = Design(pitch=h)
        base,bay = gauges(p,216),shell(p)
        control = shape(p,"stock")[:2]
        for mode in MODES:
            tag = f"{h}-{mode}"
            s,space,numbers,tests = experiment(p,mode,control,base,wire,bay)
            paths = {}
            for key,obj in {**s,"cavity":space}.items():
                name = key
                if key in ("skin","pack","cavity"):
                    name += "-"+tag
                if key=="shell":
                    name += "-"+str(h)
                if name not in shared:
                    shared[name],parts[name] = exchange(name,obj,folder)
                if key not in ("plug","cavity"):
                    paths[key] = section(shared[name])
                if key=="skin":
                    paths["lower"] = section(move(shared[name],z=-h))
            cases[tag] = dict(paths=paths,**numbers)
            solids = [v for k,v in s.items() if k!="plug"]
            restored = step(solids,folder/f"F1-{tag}.step")
            ensure(math.isclose(valid(restored,len(solids)),sum(valid(v) for v in solids),
                                rel_tol=1e-5),tag+" assembly")
            count += len(tests)
            passed += sum(t["passed"] for t in tests)
            results[tag] = dict(assembly_solids=len(solids),tests=tests,**numbers)
            print(tag,numbers,flush=True)
    run.dump(folder/"checks.json",dict(count=count,passed=passed,parts=parts,cases=results,
             environment=env,overlap_threshold_mm3=1e-5,return_mm=RETURN,rise_mm=RISE,
             scope="Inert envelope studies and sampled poses. Gain is gross cm3."))
    ensure(count==passed==920,"Check failed. Inspect checks.json")
    return cases


def review(folder, cases):
    page = (HERE/"view.html").read_text(encoding="utf8")
    ensure(page.count("__DATA__")==1,"bad template")
    html = folder/"Return.html"
    html.write_text(page.replace("__DATA__",json.dumps(cases,allow_nan=False)),
                    encoding="utf8",newline="\n")
    if shutil.which("node"):
        r = subprocess.run(["node",str(HERE/"test.cjs"),str(html)],capture_output=True,text=True)
        (folder/"viewer.log").write_text(r.stdout+r.stderr,encoding="utf8")
        r.check_returncode()
    from PIL import Image, ImageStat
    command = [str(run.blender()),"-b","--factory-startup","--disable-autoexec","-t","6",
               "--python-exit-code","1","--python",str(HERE/"render.py"),"--",str(folder)]
    result = subprocess.run(command,cwd=folder,stdout=subprocess.PIPE,stderr=subprocess.STDOUT)
    log = result.stdout.decode(errors="replace").replace(str(folder),".").replace(str(HERE.parents[1]),"<repo>")
    (folder/"render.log").write_text(log,encoding="utf8")
    ensure(result.returncode==0,log[-1200:])
    with Image.open(folder/"Nose.png") as img:
        ensure(max(ImageStat.Stat(img).stddev)>5 and "File" not in img.info,"invalid frame")


def pack(folder):
    src = folder/"source"/"engineering"
    for root,names in [(HERE,("profiles.py","build.py","render.py","view.html","test.cjs")),
                       (PREVIOUS,("front.py","make.py","figure.py")),
                       (front.PREVIOUS,("study.py",))]:
        directory = src/root.name
        directory.mkdir(parents=True)
        for n in names:
            shutil.copyfile(root/n,directory/n)
    run.pack(folder)
    print("PASS",run.verify_kit(folder/"ACS-kit.zip"),"files")


if __name__=="__main__":
    stamp = datetime.now(timezone.utc).strftime("%Y%m%d-%H%M%S-%fZ")
    job = HERE.parents[1]/".work"/"runs"/("return-"+stamp)
    review(job,geometry(job))
    pack(job)
