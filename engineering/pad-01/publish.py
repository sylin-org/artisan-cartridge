"""Rebuild the selected assembly from the earlier version and the four new parts."""
from pads import *
from make_line import page
from viewer import _mesh


def scene(folder):
    with ZipFile(LINE/"ACS-kit.zip") as old:
        for name in old.namelist():
            if name.endswith(".stl") or name in ("Live.blend","scene.json"):
                (folder/name).write_bytes(old.read(name))
    for hand in ("left","right"):
        for suffix in ("Cap","Hook"):
            name=hand+suffix
            shutil.copyfile(folder/(name+"19.stl"),folder/(name+".stl"))
    app=str(run.blender())
    for phase,file in [("render","Live.blend"),("check","Pad19.blend")]:
        r=subprocess.run([app,"-b","--factory-startup","--disable-autoexec","-t","6",
            str(folder/file),"--python-exit-code","1","--python",str(HERE/"render.py"),
            "--",str(folder),"--"+phase],cwd=folder,stdout=subprocess.PIPE,stderr=subprocess.STDOUT)
        log=r.stdout.decode(errors="replace")
        for p in (folder,ROOT,Path.home(),Path(app).parent):
            log=log.replace(str(p),".").replace(p.as_posix(),".")
        (folder/(phase+".log")).write_text(log,encoding="utf8",newline="\n")
        ensure(not r.returncode and "PASS   72 meshes" in log,log[-1000:])
        print(*(s for s in log.splitlines() if "PASS   " in s),flush=True)
    page(folder)
    (folder/"Line.html").rename(folder/"Pad19.html")


def archive(folder):
    # Small revision kit. All unchanged dependencies are in the pinned Line revision.
    kit=folder/"package"
    kit.mkdir()
    for pat in ("checks.json","*.step","*31.stl","*19.stl","*19flat.stl","*13.stl",
                "*.log","Pad19.blend","Pad19.png","Pads.png","Pad19.html","scene.json"):
        for p in folder.glob(pat):
            shutil.copyfile(p,kit/p.name)
    for name in ("pads.py","publish.py","render.py","PLAN.md"):
        shutil.copyfile(HERE/name,kit/name)
    from hashlib import sha256
    import zipfile
    files=sorted(kit.iterdir())
    sums=kit/"SHA256SUMS"
    sums.write_text("".join(sha256(p.read_bytes()).hexdigest()+"  "+p.name+"\n" for p in files),
                    encoding="utf8",newline="\n")
    target=folder/"Pads.zip"
    with ZipFile(target,"x",zipfile.ZIP_DEFLATED,compresslevel=7) as z:
        for p in files+[sums]:
            data=p.read_bytes().lower()
            ensure(not any(k in data.replace(b'\\',b'/') for k in
                           (b'c:'+b'/users',b'e:'+b'/repo')),p.name)
            z.write(p,p.name)
    print("PASS",run.verify_kit(target),"verified files")


def finish(folder):
    scene(folder)
    archive(folder)
