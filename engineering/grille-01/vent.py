"""Front-to-roof apertures and two-state ribbon artwork. All dimensions in mm."""
from datetime import datetime, timezone
from pathlib import Path
import shutil
import sys

HERE = Path(__file__).resolve().parent
ENG, ROOT = HERE.parent, HERE.parents[1]
LINE = ENG/"line-01"
sys.path[:0] = [str(LINE), str(ENG/"pad-01")]
import form
from form import a
import pads
import slider
import make_line as pipeline
import run

# Use the existing roof's centrelines. Omit the inner pair on TWIN for a
# central spine between banks. Z and Y are local to the removable cassette.
PITCH, WIDTH, CLIP = 7.6, 3.6, .8
SILL, END = 29.2, 9.0
BANKS = {
    "upperBlank": (40, tuple(range(1,12))),
    "bridge": (0, tuple(i for i in range(-11,12) if abs(i)>1)),
}
TRAVEL_INK = ("Arrow0","Arrow1")


def slot(x):
    """A single through tool with clipped ends on both sides of the bend."""
    l,r = x-WIDTH/2, x+WIDTH/2
    top = a.prism([(l,-32),(r,-32),(r,END-CLIP),(r-CLIP,END),(l+CLIP,END),
                   (l,END-CLIP)],32,10,xy=True)
    face = a.prism([(l,34),(l,SILL+CLIP),(l+CLIP,SILL),(r-CLIP,SILL),
                    (r,SILL+CLIP),(r,34)],-32,20)
    return a.combine(top,face)


def parts():
    out = form.parts()
    for name,(z,indices) in BANKS.items():
        skin = a.move(out[name]["shape"],z=-z)
        for i in indices:
            skin = a.combine(skin,slot(i*PITCH),True)
        out[name]["shape"] = a.move(skin,z=z)
    nose = a.profiles.shape(a.P,"same")[0]
    for side,hand in pads.SIDES:
        cap,hook = pads.design(nose,side,19,.8)
        out[hand+"Cap"]["shape"] = cap
        out[hand+"Hook"]["shape"] = hook
        strip,key,ink = slider.parts(form,side)
        for suffix,z in (("Top",0),("Base",-40)):
            prefix = hand+suffix
            out[prefix+"Ribbon"]["shape"] = a.move(strip,z=z)
            driver = out[prefix+"Key"]
            driver.update(shape=a.move(key,z=z),color="#c23321")
            for name,solid in ink.items():
                detail = out[prefix+"Ink"+name]
                detail["shape"] = a.move(solid,z=z)
                if name in TRAVEL_INK:
                    detail["group"] = driver["group"]
    return out


# Reuse the frozen Line exporter, with this revision's factory and cameras.
pipeline.parts = parts
pipeline.HERE = HERE


def geometry(folder):
    bodies = pipeline.geometry(folder)
    (folder/"Line.step").rename(folder/"Grille.step")
    return bodies


def review(folder):
    pipeline.page(folder)
    film(folder)


def film(folder):
    # Use the previous insertion timing and synthesized strike with these meshes.
    pipeline.HERE = LINE
    try:
        pipeline.film(folder)
    finally:
        pipeline.HERE = HERE
    (folder/"Line.html").rename(folder/"Grille.html")


def package(folder):
    sources = {
        HERE.name: "vent.py slider.py gauges.py camera.py view.html test.cjs PLAN.md",
        "pad-01": "pads.py",
        LINE.name: "form.py make_line.py caps.py rail.py access.py motion.py click.cjs",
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
    import gauges
    folder = ROOT/".work/runs"/datetime.now(timezone.utc).strftime("grille-%Y%m%d-%H%M%S-%fZ")
    bodies = geometry(folder)
    run.dump(folder/"checks.json",gauges.check(bodies,BANKS,PITCH,WIDTH,SILL,END))
    run.dump(folder/"gaps.json",gauges.release_gaps(folder))
    pipeline.studio(folder)
    review(folder)
    package(folder)
