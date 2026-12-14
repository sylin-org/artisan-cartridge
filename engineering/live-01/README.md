# F1 TWIN · Service the middle bay

**[Download the interactive model](https://raw.githubusercontent.com/sylin-org/artisan-cartridge/main/engineering/live-01/Live.html)** · [Watch the 12-second cycle](Service.mp4) · [Get the CAD and Blender kit](ACS-kit.zip)

[![A CAD render of a vermilion tray and two board gauges pulled out of the middle of a graphite stack, with the full front set aside](Live.png)](Service.mp4)

Save [Live.html](Live.html) and open it locally in a browser. It contains the 38 meshes, controls and stereo sounds. You can work offline. **Play cycle** starts again from the closed position. For manual service, release either catch, try the front with one still engaged, release the second, remove the face and pull the slider. Both neighbors and all four side ribbons stay put.

## Three ways to try to fool it

| Try | What to look for |
|---|---|
| **4 mm short** → **Lock R** | Look up through the deck in **Pin & slot**. The pin meets the side of the straight slot. The control moves 0.45 mm and backs off without a click. Choose **Open, seat & refit** and repeat. |
| **Empty bay** → **Lock L** → **Lock R** | Both wall catches work. Neither window shows mint. With a tray present the color travels away with it. |
| **Reset** → **Windows** → **Release R** → **Remove front** | Only the right mark disappears. The left catch still holds both pieces. |

The presets load test fixtures directly. The viewer constrains actions using the tested sequence and discrete states. It has no live dynamics solver. **Inside** hides the stationary parts. **Pin & slot** isolates the tray and right catch. **Rear** removes both neighbors to expose the two port groups. Drag to orbit and use the wheel to zoom. The level **Windows** view is the calibrated direction for reading the marks.

## How it works

The [parts plan](PARTS.md) starts from the 40 mm comparison, the same-depth [lower chamfer](../return-01/README.md), the [216 mm deck](../long-floor/README.md) and [paired Pi 4B gauges](../twin-01/README.md). The empty upper and lower cases are fixtures. The middle deck carries a backplate, two dummy power paths and two colored flags. The recessed roof, diagonal side ends, projecting grip and 8 × 8 mm lower return stay in the model.

Each thumb moves 7 mm outboard. Behind it a rigid bolt slides a tongue 2.5 mm into the side wall. A 3 × 3 mm pin below the same bolt turns into the transverse leg of a 4 mm wide L slot in the tray. Slide inward to let that pin exit along the slot. The two flags sit behind holes in the sliding plates. No separate indicator linkage is needed.

The front comes forward 82 mm, then a hand carries it 236 mm left. The caddy can now come out 232 mm with external support. On return the last 4 mm of each guide forms a stop. The two ends of the runners meet those stops with the backplate flush. The front, its trim and its caps travel as one assembly in this study.

## What the solids say

[Checks and counterexamples](checks.json) · [Test source](checks.py) · [Proposed decision](../../docs/adr/proposed-f1-paired-catches.md)

| Experiment | Result for these dimensions |
|---|---|
| Nominal cycle | 703 seated pairs. 187 poses including the start, with no unexpected positive common volume. Another 45 samples cover recovery from a short insertion. |
| Leave one bolt outboard | Each side alone blocks a 1 mm forward pull on either the face or the tray. The wall tongue still blocks face withdrawal with the tray absent. |
| Seat the tray with lateral play | All 15 sampled bolt positions clear at each of −0.30, 0 and +0.30 mm tray offset. |
| Stop 4 mm short | Centered first contact is at 0.50 mm of bolt travel by dimension. At 0.40 mm the pin clears. At 0.60 mm common volume is 0.84 mm³. The lateral offsets shift first contact to 0.20 or 0.80 mm. |
| Remove only the pins | All 15 sampled positions allow a false closure on the short tray. |
| Pull with both bolts retracted and the face in place | Both pins obstruct 5 mm of tray travel. There is still play before contact. |
| Look straight along +Y at the window centers | A 0.1 mm square probe hits the shutter at 4.9 mm travel and sees the flag at 5.1 mm. With no tray the extended bolt exposes no flag. A visible center cannot certify a full 7 mm stroke. |
| Park the face and withdraw the caddy | At the turn the face is 13.22 mm ahead of the neighbors. The parked face clears the tray laterally by 25.5 mm. At full withdrawal the tray rear is 12 mm ahead of the middle housing. |

Open CASCADE tests use a bounding-box rejection and common-volume threshold of 0.00001 mm³. Touching is allowed. Maximum sample spacing is 0.5 mm across the bolt stroke, 5 mm for forward fascia travel and 10 mm for other nominal motions. Samples do not prove continuous clearance. The guide offset test covers lateral motion only. Warping, skew, vertical play, combined dimensional errors and deformation can change these results.

### Failures kept in the tests

- The open guide admitted 1 mm of rear overtravel. Closing the rear of each channel gives 16.8 mm³ of interference under that same attempted displacement.
- The first tongue reached |X| = 103 mm. Even released it swept through the new flag support by 36 mm³ at 23 mm of front travel. The revised tip ends at 100.5 mm when locked. This trades wall engagement for 0.7 mm minimum nominal lateral separation from the post at the tested guide extremes.
- Each untrimmed runner overlapped a cheek by 8.526 mm³ in the short-seat test. Relieving its leading 3 mm clears the cheek.

## Reproduce and inspect

The [kit](ACS-kit.zip) includes F1.step, individual placed STEP and binary STL files, Live.html, Live.png, Live.blend, Live.glb, scene.json, exchange and contact reports, logs, source and SHA256SUMS. All 38 solids were exported and reimported, with bounds and volume checks. The placed STEP was read back as 38 solids. The mesh checks include winding and edge closure.

Open **Live.blend** at frame 129 for the bench view. Jump to frame 1 and press Space to watch the whole sequence. Blender reopens the saved file in a fresh process and checks the source mesh data, units, transforms and camera framing at the 14 poses and 13 intervening midpoints. GLB uses metres and one synchronized animation. Its reimport checks all pose bounds against the source. These are driven translations with prescribed limits. The two thumb pieces and flags are grouped with their carriers, pending a physical attachment design.

From the repository root, or from the extracted kit's `source` directory, use the [workbench setup](../workbench/README.md) with Python 3.12, Blender 5.2.3 and Node 26 on PATH. On Windows the builder also searches Blender's installation directory. Each build writes a new dated directory under `.work/runs`.

```powershell
.\ACS.cmd setup
.\.venv\Scripts\python.exe -B engineering/live-01/build.py
```

In a checkout, run these independently to check the committed files.

```powershell
.\ACS.cmd verify engineering/live-01/ACS-kit.zip
node engineering/live-01/test.cjs engineering/live-01/Live.html
.\.venv\Scripts\python.exe -B engineering/live-01/checks.py
```

To regenerate the separate film, pass the new run directory to `engineering/live-01/movie.py` using the same Python. It also requires Node, FFmpeg and ffprobe. The movie uses the CAD meshes and 284 frames of the same motion at 24 fps. The two strikes come from the [synthetic listening sketch](../../docs/design/sound/clicks.py). They are timing proposals.

## Design discoveries and next bets

The most useful part is the one that leaves. Putting the mark on the tray made an empty bay distinguishable without a spring, switch or wire. The window center opens early and oblique sight lines can be misleading. A narrow registration stripe and a shadowed viewing tunnel deserve a test. Keep the shutter clear of the grip and inspect both marks from a normal seated eye height.

Next, make a single corner coupon with one bolted tongue, slot, flag and a **replaceable detent leaf** that sits relaxed at both ends. Test it with the leaf removed. The rigid stop and pin should still block the wrong motion. Then test whether vibration can walk a free slider open. Compare one-sided pulls, repeated cycles and release effort before scaling up.

This is a proposed rigid assembly. No spring, fatigue, load, acoustic, wiring, retention against vibration or thermal performance has been qualified. The separately swappable caps, ribbon end locks, board fasteners, front controls and powered displays remain open. Keep the model inert and support the parts by hand during service.
