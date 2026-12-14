"""F1 flush ribbons with a pull-through detent, all dimensions in mm."""
from datetime import datetime, timezone
import json
import math
from pathlib import Path
import shutil
import subprocess

import sys

HERE = Path(__file__).resolve().parent
ENG, ROOT = HERE.parent, HERE.parents[1]
LIVE = ENG/"live-01"
sys.path.insert(0,str(ENG/"grille-01"))
import vent
from vent import form, pads, a
from form import caps, RED, CREAM, YELLOW
import joiner
import build as live
import run
from make import exchange
from verify import ensure, valid, step
from viewer import _mesh


def parts():
    p=a.P
    out={}
    def add(name,shape,group="fixed",color="#424e56"):
        a.ensure(name not in out,name)
        out[name] = dict(name=name,shape=shape,group=group,color=color,file=name+".stl")
    body=joiner.wall(a,a.shell(p))
    nose=a.profiles.shape(p,"same")[0]
    # Registration prints recessed in all three cases, even an unused upper rail.
    for s,key in [(-1,"left"),(1,"right")]:
        printmark=form.pointers(s,False)
        body=a.combine(body,printmark,True)
        for suffix,z in [("Upper",40),("Middle",0),("Lower",-40)]:
            add(key+suffix+"Datum",a.move(printmark,z=z),color=CREAM)
    for name,z in (("lower",-40),("upper",40)):
        add(name+"Shell",a.move(body,z=z),color="#48545c")
        add(name+"Blank",a.move(nose,z=z),color="#354148")
        add(name+"Floor",a.move(a.long_floor(p,216),z=z),color="#3b4145")
    tray=a.carrier.backplate(a.long_floor(p,216))
    for s in (-1,1):
        body=a.combine(body,a.block(s,98,102,216,220,1.5,5.1))
        for y,end in [(3,7),(216,221)]:
            tray=a.combine(tray,a.block(s,97.5,102,y,end,1,5),True)
    body,bridge,_=caps.apply(a,body,nose)
    add("housing",body)
    add("bridge",bridge,"nose","#343e45")
    for s,key in [(-1,"left"),(1,"right")]:
        cap,hook=pads.design(nose,s,19,.8)
        add(key+"Cap",cap,"nose",RED if s>0 else "#ecdfbe")
        add(key+"Hook",hook,key,YELLOW)
        add(key+"Band",a.face(s,3,88,14,27,-.6,0),"nose","#101c23")
        for j in range(1 if s<0 else 2):
            x = 12+5*j
            add(key+"Index"+str(j),a.face(s,x,x+2.5,17,24,-1,-.6),"nose",CREAM if s<0 else RED)
        strip,ink=joiner.strip(form,s)
        for suffix,z in (("Top",0),("Base",-40)):
            group="rail" if s>0 and z<0 else "fixed"
            add(key+suffix+"Ribbon",a.move(strip,z=z),group,RED)
            for n,i in ink.items():
                add(key+suffix+"Ink"+n,a.move(i,z=z),group,CREAM)
    profile=json.loads((ENG/"twin-01/pi4b.json").read_text(encoding="utf8"))
    for label in "AB":
        board=a.carrier.Board(label,profile)
        tray=board.populate(tray)
        for name,shape in board.parts().items():
            color={"board":"#16836f","lead":"#efa738"}.get(name.split("-")[-1],"#a4b4bc")
            add(name,shape,"tray",color)
    add("deck",tray,"tray",RED)
    for name,(z,indices) in vent.BANKS.items():
        skin = a.move(out[name]["shape"],z=-z)
        for i in indices:
            skin = a.combine(skin,vent.slot(i*vent.PITCH),True)
        out[name]["shape"] = a.move(skin,z=z)
    ensure(len(out)==60,"Unexpected assembly count")
    return out


def offset(press=0,forward=0,park=0,pull=0,back=0):
    return dict(fixed=[0,0,0],nose=[-park,-forward,0],left=[-park+press,-forward,0],
                right=[-park-press,-forward,0],tray=[0,-pull,0],rail=[0,back,0])


def poses():
    f,k,d,c=a.FWD,a.PARK,a.PULL,caps.STROKE
    paths=[(1,"Home",()),(14,"Squeeze",(c,)),(42,"Front clear",(c,f)),(70,"Refit",(c,)),
           (82,"Caps latched",()),
           (120,"5 mm back",(0,0,0,0,5)),(163,"Ribbon out",(0,0,0,0,202)),
           (208,"At the stop",()),
           (242,"Press both",(c,)),(265,"Lift free",(c,f)),(288,"Park",(c,f,k)),
           (333,"Caddy out",(c,f,k,d)),(378,"Caddy home",(c,f,k)),(401,"Align front",(c,f)),
           (424,"Return",(c,)),(436,"Closed",())]
    return [dict(frame=t,label=n,offsets=offset(*values)) for t,n,values in paths]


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
    restored=step([v["shape"] for v in bodies.values()],folder/"Ribbon.step")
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
        if result.returncode or "PASS   60 meshes" not in log or (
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
    html=folder/"Ribbon.html"
    html.write_text(page,encoding="utf8",newline="\n")
    proc=subprocess.run(["node",str(HERE/"test.cjs"),str(html)],capture_output=True,text=True)
    (folder/"viewer.log").write_text(proc.stdout+proc.stderr,encoding="utf8",newline="\n")
    print(proc.stdout,proc.stderr[:900])
    proc.check_returncode()


def film(folder):
    r=subprocess.run(["node",str(HERE/"click.cjs"),str(folder/"Ribbon.html"),
                      str(folder/"Click.mp4")],capture_output=True,text=True)
    print(r.stdout,r.stderr[-800:])
    r.check_returncode()
    (folder/"film.log").write_text(r.stdout,encoding="utf8",newline="\n")
    (folder/"strike.wav").unlink(missing_ok=True)


def package(folder):
    sources = {
        HERE.name: "ribbon.py joiner.py evaluate.py coupon.py camera.py view.html test.cjs click.cjs PLAN.md",
        "grille-01": "vent.py gauges.py slider.py",
        "pad-01": "pads.py",
        "line-01": "form.py make_line.py caps.py rail.py access.py motion.py",
        "live-01": "engine.js studio.py assembly.py build.py",
        "return-01": "profiles.py", "long-floor": "study.py", "twin-01": "carrier.py pi4b.json",
        "deep-front": "front.py figure.py make.py", "../docs/design/sound": "Fascia.wav clicks.py",
    }
    for study,files in sources.items():
        target = folder/"source"/"engineering"/study
        target.mkdir(parents=True,exist_ok=True)
        for f in files.split():
            shutil.copyfile(ENG/study/f,target/f)
    run.pack(folder)
    print("PASS",run.verify_kit(folder/"ACS-kit.zip"),"verified archive files")


if __name__=="__main__":
    from evaluate import check
    import coupon
    folder = ROOT/".work/runs"/datetime.now(timezone.utc).strftime("ribbon-%Y%m%d-%H%M%S-%fZ")
    bodies = geometry(folder)
    run.dump(folder/"checks.json",check(bodies))
    coupon.build(folder,a)
    studio(folder)
    page(folder)
    film(folder)
    package(folder)
