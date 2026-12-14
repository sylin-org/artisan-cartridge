"""Regenerate the integrated virtual F1 from the reference models."""
import base64
from datetime import datetime, timezone
import io
import json
import math
import os
from pathlib import Path
import shutil
import subprocess
import wave

import assembly as a
from assembly import HERE, ENG, ROOT
from make import exchange
import run
from verify import ensure, valid, step
from viewer import _mesh


def solids(folder):
    folder.mkdir(parents=True)
    print(folder,flush=True)
    report = dict(environment=run.doctor(True),parts={})
    bodies = a.build()
    scene = dict(fps=24,poses=a.poses(),parts=[],
                 lock=a.LOCK,throw=a.THROW,forward=a.FWD,park=a.PARK,pull=a.PULL,short=a.SHORT)
    for k,part in bodies.items():
        _,report["parts"][k] = exchange(k,part["shape"],folder)
        scene["parts"].append({key:v for key,v in part.items() if key!="shape"})
    model = step([v["shape"] for v in bodies.values()],folder/"F1.step")
    report["assembly_mm3"] = valid(model,len(bodies))
    ensure(math.isclose(report["assembly_mm3"],sum(p["volume_mm3"] for p in
                        report["parts"].values()),rel_tol=1e-5),"Assembly volume changed")
    run.dump(folder/"scene.json",scene)
    run.dump(folder/"exchange.json",report)
    print(f"PASS   {len(bodies)} bodies and assembly reimported",flush=True)
    return bodies


def studio(folder):
    from PIL import Image, ImageStat
    app = str(run.blender())
    scene = folder/"Live.blend"
    for phase,existing,tail in (("render",[],["--glb"]),("reopen",[str(scene)],["--check"])):
        cmd = [app,"-b","--factory-startup","--disable-autoexec","-t","6",*existing,
               "--python-exit-code","1","--python",str(HERE/"studio.py"),"--",str(folder),*tail]
        proc = subprocess.run(cmd,cwd=folder,stdout=subprocess.PIPE,stderr=subprocess.STDOUT)
        log = proc.stdout.decode(errors="replace")
        for path,name in [(folder,"."),(ROOT,"<repo>"),(Path.home(),"<home>"),
                          (Path(app).parent,"<Blender>")]:
            log = log.replace(str(path),name).replace(path.as_posix(),name)
        (folder/(phase+".log")).write_text(log,encoding="utf8",newline="\n")
        if proc.returncode or "PASS   38 meshes" not in log or (
                phase=="render" and "PASS   Live.glb" not in log):
            raise RuntimeError(log[-1700:])
        print(phase,*(s for s in log.splitlines() if "PASS   " in s),flush=True)
    with Image.open(folder/"Live.png") as im:
        ensure(im.size==(1440,960) and max(ImageStat.Stat(im).stddev)>5,"Invalid hero render")
        ensure("File" not in im.info,"Embedded image path")
    ensure(os.fsencode(Path.home()).lower() not in scene.read_bytes().lower(),"Local path")


def sounds():
    # Isolate the two strikes in our synthetic listening sketch.
    with wave.open(str(ROOT/"docs/design/sound/Fascia.wav"),"rb") as w:
        for at in (.535,1.012):
            buf = io.BytesIO()
            with wave.open(buf,"wb") as clip:
                clip.setparams(w.getparams())
                w.setpos(round((at-.009)*w.getframerate()))
                clip.writeframes(w.readframes(round(.17*w.getframerate())))
            yield "data:audio/wav;base64,"+base64.b64encode(buf.getvalue()).decode("ascii")


def page(folder):
    data = json.loads((folder/"scene.json").read_text(encoding="utf8"))
    for part in data["parts"]:
        part.update(_mesh(folder/part["file"]))
    data["sound"] = list(sounds())
    template = (HERE/"template.html").read_text(encoding="utf8")
    for key,value in [("ENGINE",(HERE/"engine.js").read_text(encoding="utf8")),
                      ("DATA",json.dumps(data,separators=(",",":"),allow_nan=False)),
                      ("CONTROLS",(HERE/"controls.js").read_text(encoding="utf8"))]:
        token = "__"+key+"__"
        ensure(template.count(token)==1,"Missing "+token)
        template = template.replace(token,value)
    html = folder/"Live.html"
    html.write_text(template,encoding="utf8",newline="\n")
    proc = subprocess.run(["node",str(HERE/"test.cjs"),str(html)],text=True,capture_output=True)
    (folder/"viewer.log").write_text(proc.stdout+proc.stderr,encoding="utf8",newline="\n")
    print(proc.stdout,proc.stderr[:900])
    proc.check_returncode()


def pack(folder):
    for study,files in {
            HERE.name:"assembly.py build.py checks.py studio.py engine.js controls.js template.html test.cjs PARTS.md movie.py frames.cjs",
            "return-01":"profiles.py","long-floor":"study.py","twin-01":"carrier.py pi4b.json",
            "deep-front":"front.py figure.py make.py","../docs/design/sound":"Fascia.wav clicks.py"
            }.items():
        target = folder/"source"/"engineering"/study
        target.mkdir(parents=True,exist_ok=True)
        for f in files.split():
            shutil.copyfile(ENG/study/f,target/f)
    run.pack(folder)
    print("PASS  ",run.verify_kit(folder/"ACS-kit.zip"),"files with verified hashes")


def build():
    import checks
    stamp = datetime.now(timezone.utc).strftime("%Y%m%d-%H%M%S-%fZ")
    folder = ROOT/".work"/"runs"/("live-"+stamp)
    bodies = solids(folder)
    run.dump(folder/"checks.json",checks.check(bodies))
    studio(folder)
    page(folder)
    pack(folder)


if __name__=="__main__":
    build()
