# F1 · One motion, one click

[Watch the four-second cutaway with sound](Click.mp4) · [Operate the stack offline](Ribbon.html) · [Download the CAD kit and small test pieces](ACS-kit.zip)

[![Graphite TWIN stack with unbroken vermilion ribbons, tiny LOCK inscriptions and wraparound grilles](Ribbon.png)](Ribbon.html)

Slide the ribbon forward until the ivory tips meet. Pull straight back on the six grooves to remove it. The amber caps still release the fascia independently.

The lettering stays with the tip. LOCK is 2.7 mm high, down from 6 mm. The separate catch, button recess, notch at the top of the ribbon and double chevrons are gone. The entire band is one solid, with the markings supplied as separate flush color volumes. The two engraved diagonals still meet the sloping ends.

| [Previous push release](../grille-01/README.md) | Pull-through detent |
|---|---|
| [![Previous ribbon with grooved button, paired chevrons and large word](../grille-01/Detail.png)](../grille-01/Detail.png) | [![Continuous side ribbon with small lettering next to the ivory tip](Detail.png)](Detail.png) |

## Hidden detail

The lower dovetail reaches the blind end of its track at Y23.2. That stop puts the rear flush at Y220 and both triangles at Y31.6. The upper shoe starts at Y36 so the two ends cannot compete to set depth. Both shoes resist straight outward removal.

At the back, the final section of the lower shoe becomes a spring leaf. A small bump on the leaf rides over the edge of the track and drops into a shallow pocket. The ramps work in both directions. The small part that bends belongs to the replaceable ribbon.

- The leaf is 1.6 mm thick and 2.5 mm tall. The model bends it over 15.2 mm and translates the tip by at most 0.70 mm in nominal travel.
- The bend occurs in the last 4.45 mm. The unloaded leaf fits in the pocket for the final 0.15 mm. The hard stop fixes exact alignment.
- **LOCK identifies the seated position.** The detent yields to a rearward pull. Alignment cannot certify holding force or prove that the second dovetail is engaged. No stack lifting or transport qualification follows from this study.

Choose **Seat the ribbon** and **Marks** in the viewer. The interactive model, Blender and GLB show the exterior travel with the hidden leaf in its rest shape. The film adds a dimensioned section through the lower track with the prescribed bend. The click is a synthesized listening cue at the stop. No physical sound was measured.

## What the tests say

[Plan](PLAN.md) · [Measurements](checks.json) · [Design proposal](../../docs/adr/proposed-f1-ribbon-detent.md)

| Probe | Result |
|---|---|
| CAD exports | 60 solids including color fills, individual STEP and closed STL checks, assembled STEP volume agreement |
| Nominal service | 243 sampled positions, 1,770 candidate pairs per position, no unintended common volume above 0.00001 mm³ with the prescribed bend |
| Cam travel | 55 samples per hand over 5 mm including the four ramp boundaries. A rigid bump conflicts where lift is needed. Bent profiles clear |
| Overrun and sideways pull | Forward 0.05 mm meets only the lower stop. A 1 mm outward move interferes with both shoes when seated and 5 mm back |
| Incomplete capture | At 185 mm back only the lower shoe obstructs the same outward move. At 197 mm both clear |
| Unchanged front | Both five-rib cap gauges and all 31 frontal ventilation probes passed. The fascia can still latch with a caddy 4 mm short |
| Review files | 60 reopened Blender meshes at 16 poses and 15 midpoints. GLB pose bounds checked. Viewer exercised at 214 frames across six views. Movie decoded at 120 frames with a stereo cue |

The ±0.35 mm offset trials showed why the stop and pocket should reference the same shell. Following the wrong member rigidly can bind the tracks. Sharing a −0.35 mm lateral error equally produced a 0.001563 mm³ clash in the unloaded shape. An extra 0.025 mm of prescribed leaf deflection cleared it. With the lower shell setting depth, both longitudinal shifts cleared.

A separate local sweep shifts the leaf from 0.15 mm inward to 0.50 mm outward and the pocket by ±0.25 mm. Required peak displacement ranges from 0.20 to 0.85 mm. The worst tested combination requires 0.25 mm of deflection even at home. The [contact checks](evaluate.py) verify geometry under assumed displacements. They leave stress, the actual deformation, retention, wear and the audible click unresolved.

## Design discoveries and next bets

The piece that gives the click can live almost an entire case length away from the marks. This keeps the front corner simple and limits rubbing to the end of travel. The most informative first print is a short section of that rear joint.

The kit’s **coupon** directory contains a 35 mm test track and a 32 mm ribbon tail derived from the actual STEP assembly. The two adjacent wall sections are joined at nominal pitch with a new local stop. Use **Seated.step** for the assembled view. The individual STEP and STL parts are oriented with their cut ends down for separate slicing. The fixture passed 18 sampled positions and three interference controls. It isolates the click and omits full-length warp, independent shell motion and the tip marks.

Start with an inert fit check. Inspect the thin root and the ledge over the pocket in the slicer, then compare insertion and removal effort, residual set and repeated seating. The cut-end orientation puts layer interfaces across the leaf. Treat it as an orientation trial. Compare an alternative orientation before drawing conclusions about life. The full ribbon and case must use matching tracks with a rear pocket.

## Reproduce

Built from [Grille 01 at dce2314](https://github.com/sylin-org/artisan-cartridge/commit/dce2314d367d774d70faabfe1ed8c061adf5b0c8). Use the [workbench](../workbench/README.md) with Python 3.12, Blender 5.2.3, Node 26, FFmpeg and ffprobe. The kit contains source, Ribbon.step, individual exports, sample pieces, the operating viewer, Live.blend, Live.glb, the film, both stills, version details, logs and SHA256SUMS. Live.png is the overview shown as Ribbon.png here.

From the checkout root or extracted source directory, run the following for a new dated output under `.work/runs`.

```powershell
.\ACS.cmd setup
.\.venv\Scripts\python.exe -B engineering/ribbon-01/ribbon.py
```

Check the published files from the repository root.

```powershell
.\ACS.cmd verify engineering/ribbon-01/ACS-kit.zip
node engineering/ribbon-01/test.cjs engineering/ribbon-01/Ribbon.html
```
