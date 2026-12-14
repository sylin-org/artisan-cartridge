# F1 TWIN · Around the corner

[Operate the stack offline](Grille.html) · [Hear the last 17 mm](Click.mp4) · [Explore the CAD kit](ACS-kit.zip)

[![Three graphite F1 cartridges with a single right-hand grille on top, two banks over the middle TWIN and a closed bottom fascia](Grille.png)](Grille.html)

The GIMP sketch put a bank of vents right on the fold of the fascia. From overhead, the eleven slots pick up the rear roof grille’s spacing. From a chair, you can still see the dark ends under the overhang. That second view matters most in a stack.

## Three faces on one pitch

[![Continuous slots turn from the horizontal roof down the slope, with a flat shoulder beside the right cap](Bend.png)](Bend.png)

| Bay | Arrangement | Straight front passage tested | Clear vertical probes |
|---|---|---:|---:|
| Top | 11 slots at right | 190.08 mm² | 11 of 11 |
| TWIN | Two banks of 10 | 345.60 mm² | 0 of 20 |
| Bottom | Closed comparison | No grille | No grille |

Each slot is a single through cut with 0.8 mm clips at both ends. The 3.6 mm width on 7.6 mm centers leaves 4 mm between cuts. Slot centers share the shell roof’s X coordinates. The front ends stop 2.2 mm above the black bands. The rear ends leave a 12.2 mm land. The uninterrupted 26.8 mm center strip on TWIN separates A from B.

A 3.2 × 5.4 mm rectangular gauge passed straight through each opening from Y−38 to Y40 at local Z30.2 to 35.6, with all parts in place. The table sums the gauge sections. A 3.8 mm wide gauge hit every opening. The same nominal probes all failed against the closed control. A separate box checked that each cut continues through the bend.

The first vertical test expected only the upper fascia lip to block a probe at Y−9 to −7. It also found the upper tray grip over the six innermost TWIN probes. The [regression](gauges.py) now checks for both obstructions. There is 0.8 mm between the two skins at that overlap. These probes establish straight paths at the sampled locations. They leave lateral flow, pressure drop, heat rejection, wiring and any filter or duct untested.

## Watch the lettering move

| [Earlier control](../line-01/README.md) | One continuous release |
|---|---|
| [![Separate orange catch above a fixed mark](../line-01/Detail.png)](../line-01/Detail.png) | [![Top key raised and lower key pressed with the same axial position](Detail.png)](Detail.png) |

The little orange tab used to look like a second cap button. The new, deeper red paddle carries the chevrons and tapers up to the grooved tooth. Only the cap pads are amber. The mating notch, engraved diagonals, housing, ribbon tracks and 220 mm envelope stay put. The lower dovetail runs under a relieved heel on the paddle. A first pass with a narrow neck still read as two controls.

Open **Seat the ribbon**, choose **Side** and step from *Aligned* to *Ribbon locked*. At frame 208 the two triangles line up, but the chevrons sit 2 mm below LOCK. At 220 they rise into line. At frame 120 the ribbon stops 5 mm short and both cues disagree. The short film slows the last part of this sequence and uses a synthetic click.

The triangles indicate travel relative to the lower shell. The lettering indicates key height. A raised key without an upper shell could show the same marks. Neither cue measures load capacity, confirms both dovetails are captured or proves that the caddy is home.

## Evidence and outstanding risks

- The [plan](PLAN.md) and [checks](checks.json) cover the 40 mm stack, both [five-rib pressure tabs](../pad-01/README.md) and the measured openings. All 72 solids, including separate color fills, passed STEP and closed mesh checks. The assembled STEP was reloaded and its volume checked.
- The nominal service sequence cleared at 259 sampled positions, with 2,556 candidate pairs per position and a 0.00001 mm³ overlap threshold. The sampling follows the [Line protocol](../line-01/README.md). Discrete poses can miss a collision between samples.
- Both handed keys showed [0.30 mm minimum distance](gaps.json) to their webs at nine stroke positions each on STEP readback. A raised key blocks 0.4 mm rear travel. The model also obstructs early rise, a jammed key and a 2.4 mm overpress. The ±0.35 mm relative wall shifts can still bind when the ribbon follows the lower case alone.
- Both pressure tabs cleared the 18 mm sphere at the central crest and the two adjacent ribs. A caddy 4 mm short still allows the front to latch. Spring return, keepers, reach between adjacent stacks, fatigue and independent tray retention are open.
- Blender reopened 72 meshes at 18 poses and 17 midpoints. Reimport of the animated GLB checked pose bounds. Viewer tests rendered 214 frames across five views. The offline renderer omits cast shadows, so more red can show through the slots. The movie passed a full decode of 120 frames with audio.

## Design discoveries and next bets

Keep the single bank as the quiet default. Reserve the pair for TWIN when the hardware can use both openings. The central gap makes the two halves legible before any lettering goes on. The openings also occupy the space a tall display or harness might need. Preserve the option of a closed fascia.

Try a short inert coupon across the fold with the actual print orientation. Check underside sag, rib deflection and how the edges feel during removal. Compare blocked and open upper surfaces with the same downstream restriction and measured pressure difference. Check whether a thumb can reliably slide the flush paddle down without pushing the ribbon back. See the [proposal](../../docs/adr/proposed-f1-wrap-grille.md).

## Reproduce

The [kit](ACS-kit.zip) contains Grille.step, individual STEP and STL files, Live.blend, Live.glb, the viewer, film, three renders, source, checks, environment versions, logs and SHA256SUMS. Live.png is the overview shown here as Grille.png. The original inputs are in [481ed69](https://github.com/sylin-org/artisan-cartridge/commit/481ed696cb5d1c5ca2f4705ae822903548331bb4).

Use [the workbench](../workbench/README.md) with Python 3.12, Blender 5.2.3, Node 26, FFmpeg and ffprobe. From the checkout root or the extracted source directory, run the following to produce a new dated folder under `.work/runs`.

```powershell
.\ACS.cmd setup
.\.venv\Scripts\python.exe -B engineering/grille-01/vent.py
```

Check the published files from the checkout root.

```powershell
.\ACS.cmd verify engineering/grille-01/ACS-kit.zip
node engineering/grille-01/test.cjs engineering/grille-01/Grille.html
```
