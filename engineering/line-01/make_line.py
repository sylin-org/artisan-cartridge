"""Build and verify the pressure cap, side joiners and sight marks."""
from datetime import datetime, timezone
import json
import math
from pathlib import Path
import shutil
import subprocess

from form import HERE, ENG, ROOT, LIVE, parts, poses
import build as live
import run
from make import exchange
from verify import ensure, valid, step
from viewer import _mesh


def geometry(folder):
    folder.mkdir(parents=True)
    print(folder,flush=True)
    env=run.doctor(True)
    env["node"]=subprocess.check_output(["node","--version"],text=True).strip()
    bodies=parts()
    checks={}
    manifest=dict(parts=[],poses=poses(),fps=24)
    for name,p in bodies.items():
        _,checks[name]=exchange(name,p["shape"],folder)
        manifest["parts"].append({k:v for k,v in p.items() if k!="shape"})
    restored=step([v["shape"] for v in bodies.values()],folder/"Line.step")
    volume=valid(restored,len(bodies))
    ensure(math.isclose(volume,sum(p["volume_mm3"] for p in checks.values()),rel_tol=1e-5),
           "Assembly volume changed")
    run.dump(folder/"exchange.json",dict(environment=env,parts=checks,assembly_mm3=volume))
    run.dump(folder/"scene.json",manifest)
    print("PASS",len(bodies),"solid and mesh round trips",flush=True)
    return bodies


def studio(folder):
    app=str(run.blender())
    for phase,existing in [("render",[]),("reopen",[str(folder/"Live.blend")])]:
        args=[app,"-b","--factory-startup","--disable-autoexec","-t","6",*existing,
              "--python-exit-code","1","--python",str(HERE/"camera.py"),"--",str(folder),
              "--check" if existing else "--glb"]
        result=subprocess.run(args,cwd=folder,stdout=subprocess.PIPE,stderr=subprocess.STDOUT)
        log=result.stdout.decode(errors="replace")
        for item,sub in [(folder,"."),(ROOT,"<repo>"),(Path.home(),"<home>"),
                         (Path(app).parent,"<Blender>")]:
            log=log.replace(str(item),sub).replace(item.as_posix(),sub)
        (folder/(phase+".log")).write_text(log,encoding="utf8",newline="\n")
        if result.returncode or "PASS   72 meshes" not in log or (
                not existing and "PASS   Live.glb" not in log):
            raise RuntimeError(log[-1700:])
        print(phase,*(s for s in log.splitlines() if "PASS   " in s),flush=True)


def page(folder):
    data=json.loads((folder/"scene.json").read_text(encoding="utf8"))
    for p in data["parts"]:
        p.update(_mesh(folder/p["file"]))
    data["sound"]=list(live.sounds())
    page=(HERE/"view.html").read_text(encoding="utf8")
    for token,blob in [("__ENGINE__",(LIVE/"engine.js").read_text(encoding="utf8")),
                       ("__DATA__",json.dumps(data,separators=(",",":"),allow_nan=False))]:
        ensure(page.count(token)==1,token)
        page=page.replace(token,blob)
    html=folder/"Line.html"
    html.write_text(page,encoding="utf8",newline="\n")
    proc=subprocess.run(["node",str(HERE/"test.cjs"),str(html)],capture_output=True,text=True)
    (folder/"viewer.log").write_text(proc.stdout+proc.stderr,encoding="utf8",newline="\n")
    print(proc.stdout,proc.stderr[:900])
    proc.check_returncode()


def film(folder):
    r=subprocess.run(["node",str(HERE/"click.cjs"),str(folder/"Line.html"),
                      str(folder/"Click.mp4")],capture_output=True,text=True)
    print(r.stdout,r.stderr[-800:])
    r.check_returncode()
    (folder/"film.log").write_text(r.stdout,encoding="utf8",newline="\n")
    (folder/"strike.wav").unlink()


def pack(folder):
    for study,files in {
            HERE.name:"form.py make_line.py caps.py rail.py access.py motion.py camera.py view.html test.cjs click.cjs PLAN.md",
            LIVE.name:"engine.js studio.py assembly.py build.py",
            "return-01":"profiles.py","long-floor":"study.py","twin-01":"carrier.py pi4b.json",
            "deep-front":"front.py figure.py make.py","../docs/design/sound":"Fascia.wav clicks.py"
            }.items():
        target=folder/"source"/"engineering"/study
        target.mkdir(parents=True,exist_ok=True)
        for f in files.split():
            shutil.copyfile(ENG/study/f,target/f)
    run.pack(folder)
    print("PASS",run.verify_kit(folder/"ACS-kit.zip"),"verified archive files")


if __name__=="__main__":
    from motion import check
    folder=ROOT/".work"/"runs"/datetime.now(timezone.utc).strftime("line-%Y%m%d-%H%M%S-%fZ")
    bodies=geometry(folder)
    run.dump(folder/"checks.json",check(bodies))
    studio(folder)
    page(folder)
    film(folder)
    pack(folder)
