"""Rebuild the current F1 study from an isolated Python installation."""
import argparse
from dataclasses import asdict
from datetime import datetime, timezone
from hashlib import sha256
from importlib.metadata import version
import json
import os
from pathlib import Path
import platform
import shutil
import subprocess
import sys
from zipfile import ZipFile, ZIP_DEFLATED

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[1]
sys.path.insert(0, str(HERE))
LOCK = HERE/"requirements-win-py312.txt"


def blender():
    override = os.environ.get("ACS_BLENDER")
    if override:
        if not Path(override).is_file():
            raise FileNotFoundError("ACS_BLENDER must point to blender.exe")
        return Path(override).resolve()
    program = shutil.which("blender")
    if program:
        return Path(program)
    base = Path(os.environ.get("ProgramFiles", "C:/Program Files"))/"Blender Foundation"
    return next(iter(sorted(base.glob("Blender */blender.exe"),reverse=True)),None)


def doctor(studio):
    import OCP
    from OCP.BRepPrimAPI import BRepPrimAPI_MakeBox
    from verify import ensure, valid
    import numpy
    import vtkmodules.vtkCommonCore as vtk
    from PIL import Image
    packages = {}
    for item in LOCK.read_text().splitlines():
        if item and not item.startswith("#"):
            k, pin = item.split("==")
            packages[k] = version(k)
            ensure(packages[k] == pin, f"{k} requires {pin}. Run ACS.cmd setup.")
    ensure(sys.version_info[:2]==(3,12),"Use Python 3.12")
    probe = valid(BRepPrimAPI_MakeBox(10.,20.,5.).Shape())
    ensure(abs(probe-1000.)<1e-6,"Reference volume failed")
    report = dict(python=platform.python_version(),platform=platform.system(),
                  architecture=platform.machine(),ocp=OCP.__version__,vtk=vtk.vtkVersion.GetVTKVersion(),
                  packages=packages, reference_box_mm3=round(probe,6))
    if studio:
        exe = blender()
        if not exe:
            raise FileNotFoundError("No Blender found. Set ACS_BLENDER or build with --cad-only.")
        output = subprocess.check_output([str(exe),"--version"],text=True)
        report["blender"] = output.splitlines()[0]
    return report


def dump(file, result):
    file.write_text(json.dumps(result,indent=2,ensure_ascii=False,allow_nan=False)+"\n",
                    encoding="utf-8", newline="\n")


def model_run(pitch, folder, environment, front="delta"):
    from model import Design, build
    from verify import exchange, motion, ensure
    import viewer
    config = Design(pitch=pitch,front=front)
    shapes = build(config)
    outputs = exchange(shapes,folder,depth=config.depth,ribbon_start=config.ribbon_start)
    probes = motion(config,shapes)
    results = dict(design=asdict(config), environment=environment, exchange=outputs,
                   scope="Rigid solids and sampled motion only. No fitted electronics, latch or load tests.",
                   count=len(probes), passed=sum(int(p["passed"]) for p in probes), probes=probes)
    dump(folder/"checks.json",results)
    expected = 153 if config.front=="delta" else 119
    ensure(results["count"]==results["passed"]==expected,"Failed sampled poses. See checks.json.")
    viewer.build(folder, folder/"ACS-review.html")
    return results


def studio_run(folder):
    from PIL import Image, ImageStat
    app = str(blender())
    scene = folder/"ACS-review.blend"
    for phase, existing, tail in (("render",[],[]),("reopen",[str(scene)],["--check"])):
        command = [app,"-b","--factory-startup","--disable-autoexec","-t","6",*existing,
                   "--python-exit-code","1","--python",str(HERE/"studio.py"),"--",str(folder),*tail]
        proc = subprocess.run(command,cwd=folder,stdout=subprocess.PIPE,stderr=subprocess.STDOUT)
        text = proc.stdout.decode(errors="replace").replace(str(folder),".").replace(str(ROOT),"<repo>")
        (folder/(phase+".log")).write_text(text,encoding="utf-8")
        if proc.returncode or (phase=="reopen" and "PASS   5 objects" not in text):
            raise RuntimeError(text[-1500:])
    with Image.open(folder/"ACS-review.png") as image:
        image.load()
        if image.size!=(1280,832) or max(ImageStat.Stat(image).stddev)<5:
            raise ValueError("Unexpected rendered dimensions or blank frame")
        if "File" in image.info:
            raise ValueError("The render still embeds the local scene path")
    if os.fsencode(Path.home()).lower() in scene.read_bytes().lower():
        raise ValueError("The review file includes a local home directory")


def pack(folder):
    # Store all production inputs with the output. Keep the source tree small.
    src = folder/"source"/"engineering"/"workbench"
    src.mkdir(parents=True)
    for file in (*HERE.glob("*.py"), LOCK, HERE/"viewer.html"):
        shutil.copyfile(file,src/file.name)
    shutil.copyfile(ROOT/"ACS.cmd",folder/"source"/"ACS.cmd")
    files = sorted(p for p in folder.rglob("*") if p.is_file())
    manifest = folder/"SHA256SUMS"
    manifest.write_text("".join(sha256(p.read_bytes()).hexdigest()+"  "+
                                p.relative_to(folder).as_posix()+"\n" for p in files),
                        encoding="utf-8", newline="\n")
    package = folder/"ACS-kit.zip"
    with ZipFile(package,"x",ZIP_DEFLATED,compresslevel=7) as z:
        for p in files+[manifest]:
            z.write(p,p.relative_to(folder).as_posix())
    verify_kit(package)


def verify_kit(package):
    with ZipFile(package) as z:
        lines = z.read("SHA256SUMS").decode().splitlines()
        paths = set()
        for line in lines:
            expected,name = line.split("  ",1)
            if name in paths or sha256(z.read(name)).hexdigest()!=expected:
                raise ValueError("Archive mismatch: "+name)
            paths.add(name)
        if len(z.namelist())!=len(paths)+1 or paths|{"SHA256SUMS"}!=set(z.namelist()):
            raise ValueError("Unexpected archive members")
        return len(paths)


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    cmd = parser.add_subparsers(dest="action",required=True)
    cmd.add_parser("doctor",help="Check installed packages, solid volume and Blender")
    verify = cmd.add_parser("verify",help="Validate the recorded package against its manifest")
    verify.add_argument("archive",nargs="?",type=Path,default=HERE.parent/"delta-front"/"ACS-kit.zip")
    run = cmd.add_parser("build",help="Build a fresh review package")
    pitch = run.add_mutually_exclusive_group()
    pitch.add_argument("--pitch",choices=[40,50],type=int,default=50)
    pitch.add_argument("--compare", action="store_true",help="Compare both pitches in one review")
    run.add_argument("--front",choices=["delta","square"],default="delta",
                     help="Receding side tops (default) or original vertical ends")
    run.add_argument("--cad-only",action="store_true",help="Skip Blender, keep the offline viewer")
    run.add_argument("--open",action="store_true",help="Show the new interactive review in your browser")
    args = parser.parse_args()
    if args.action=="verify":
        print("Verified",verify_kit(args.archive),"files")
        return
    if args.action=="doctor":
        print(json.dumps(doctor(True),indent=2))
        return
    env = doctor(not args.cad_only)
    base = ROOT/".work"/"runs"/datetime.now(timezone.utc).strftime("%Y%m%d-%H%M%S-%fZ")
    for pitch_mm in ([50,40] if args.compare else [args.pitch]):
        folder = base/str(pitch_mm)
        folder.mkdir(parents=True)
        print("ACS build",folder,flush=True)
        report = model_run(pitch_mm,folder,env,args.front)
        if not args.cad_only:
            studio_run(folder)
        pack(folder)
        print(f"PASS   {report['passed']} checks, {report['exchange']['assembly_solids']} solids",flush=True)
    if args.compare:
        import viewer
        folder = base
        viewer.build(base/"50", base/"ACS-review.html", base/"40")
    print("Open",folder/"ACS-review.html",flush=True)
    if args.open:
        import webbrowser
        webbrowser.open((folder/"ACS-review.html").as_uri())


if __name__=="__main__":
    main()
