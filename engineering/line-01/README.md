# F1 TWIN · Follow the seam

[Open the offline model](Line.html) · [Watch the four-second close-up](Click.mp4) · [Download the CAD kit](ACS-kit.zip)

Next experiment · [Compare three pressure-tab lengths and the effect of a beveled opening](../pad-01/README.md).

[![F1 stack with an uninterrupted front, a ribbed pressure pad, two flush red ribbons and cream locking marks](Line.png)](Line.html)

The creator's sketch put an orange pressure tab on the cap, gave the blue ribbon end the same slope as the lozenge and drew two black lines down the case. In this experiment the last part of the line moves.

### Look at the lower right ribbon

[![A pair of ivory triangles meet below the raked tip. A ribbed orange tooth completes the upper edge beside the slanted LOCK lettering.](Detail.png)](Click.mp4)

Save **Line.html** and open it in a browser. Choose **Seat the ribbon**. Pause and step with the arrow buttons, or drag the timeline. The direction chevrons point forward on both sides. The slanted block letters are original outlines. The two opposite triangles near the acute corner indicate position. Their common centerline is 31.6 mm behind the front foot.

| Frame | What you see | What it means |
|---|---|---|
| 120 | Two tips 5 mm apart | The ribbon is short. The tooth would hit the wall if it rose. |
| 208 | The tips meet. A break remains in the dark diagonal. | The ribbon is in position. The tooth is still depressed. |
| 220 | The ribbed tooth rises 2 mm into the upper shell. | The upper catch is engaged at the nominal position. |

The mark on the lower case and the actual catch on the upper one refer to different shells. That distinction matters. A tooth can engage a single upper case even if the lower one is missing. The lower arrow then has no mate. Neither cue verifies the full length of both dovetails or the strength of the joint.

## What changed

**Press the caps** moves both ribbed pads 2 mm inwards. Each carries a hook running in a pocket in the 12 mm wall. One remaining hook blocks a 1 mm forward pull. Use **Hook** for the exposed view. The previous [front sliders](../live-01/README.md) occupied part of the center. The two dark identification bands here span 170 mm in total, up from 134 mm. They represent fascia space, with no screen or electronics installed.

**Slide out TWIN** follows the 216 mm caddy and backplate through the opening. There are no L slots, tray pins or colored flags in this revision. The blind guide ends still limit inward travel. The front can latch with the tray 4 mm short. This loses a useful check from the earlier design. Keep tray retention and its status indication open as a separate problem.

**Seat the ribbon** retracts the lower right tooth, slides the strip 202 mm to the rear, then reverses. Each 19.2 mm tall web steps back 10.56 mm from the lower point to the upper corner. The 22/40 slope repeats in the 0.6 mm leading bevel, the pressure ribs and the black incisions. Two parallel grooves 22 mm apart meet successive ribbon corners. One uninterrupted line would miss the next corner by that same roof setback.

The 1.75 mm web sits on a 2 mm deep rebate. The original outer channel is moved inward by 2 mm. Grip grooves replace raised rear ribs, so the nominal outside width stays 220 mm. The design changes the track position and needs a matching shell and ribbon. The earlier tracks remain the control. The ivory shapes are 0.30 mm flush color volumes used for rendering and placement. The same outlines could be masked, printed or filled. No individual letter fasteners are implied.

## Evidence and limits

[Acceptance plan](PLAN.md) · [Exact recorded results](checks.json) · [Proposed decision](../../docs/adr/proposed-f1-side-index.md)

- All 72 solids including separate color volumes passed BRep validation, individual STEP readback and closed STL checks. The complete placed STEP was read back and its volume compared. Blender reopened 72 meshes at 18 poses and 17 midpoints. The animated GLB passed reimport checks at the poses.
- The 2,556 possible seated pairs use bounding-box rejection followed by Open CASCADE common volumes for candidates. All 259 sampled positions of the three nominal sequences cleared. These include repeated positions. The positive volume threshold is 0.00001 mm³. Sampling intervals are at most 0.25 mm for the tab strokes, 1 mm over the first 5 mm of ribbon motion, 5 mm over the front pull and 10 mm on longer movements. This does not prove continuous clearance.
- A raised key allows 0.30 mm of rear travel. At 0.40 mm there is 0.28 mm³ of geometric interference. A depressed key permits removal. The fixed shoulder obstructs 1 mm of forward overtravel. A 2.4 mm press hits the end of the key recess.
- One local tolerance test shifted the upper case by ±0.35 mm. A ribbon rigidly following the lower case could bind. Sharing lateral error equally and following the upper shell fore and aft cleared the tested interfaces. The latter shifts the arrow pair by up to 0.35 mm. The bevel helps soften a step between two shells that cannot both be exactly flush.
- A spherical Ø18 mm fingertip gauge touches each exposed pressure tab through five positions. It conflicts with an identical neighboring case at horizontal center distances of 220, 226.5 and 232 mm. At 237 mm the gauge clears by just 0.10 mm. This is one contact pose, without a hand, approach path or human comfort allowance.

### Design discoveries and next bets

The lower tips make a tiny assembly gauge. The upper notch is easiest to see when the moving tooth itself completes the angled edge. Keep both. Give the tray a distinct positive catch near the ribbed grip that can be checked before replacing the face. For tightly packed rows, try a front-accessible bevel on the outermost cap edge or a narrow service key.

The slider motions, hook returns and timing of the synthetic clicks are prescribed. There are no springs, keepers, tool-free cap attachment details, material flex models, loads or physical tests in this revision. The moving parts need lateral capture and a real release mechanism. A first coupon should compare a replaceable leaf with a guided sprung tab under repeated use. Also test the roughly 1.8 mm material left between the pressure-hook pocket and the nearby incision. Keep the stack supported and unpowered.

## Reproduce

The [kit](ACS-kit.zip) contains Line.step, individual CAD and mesh exports, Live.blend, Live.glb, the offline viewer, the close-up, mount positions, reports, source and SHA256SUMS. The hero is Live.png inside the kit and Line.png here. In the [workbench](../workbench/README.md) environment, use Python 3.12, Blender 5.2.3, Node 26, FFmpeg and ffprobe. Run from the checkout root or the extracted kit's source directory.

```powershell
.\ACS.cmd setup
.\.venv\Scripts\python.exe -B engineering/line-01/make_line.py
```

Each build creates a dated directory in `.work/runs`. Check the committed package and viewer from a checkout with these commands.

```powershell
.\ACS.cmd verify engineering/line-01/ACS-kit.zip
node engineering/line-01/test.cjs engineering/line-01/Line.html
```

The short film slows the final 17 mm of the same insertion path and pauses with the arrows aligned. The stereo strike is sampled from the [ACS sound sketch](../../docs/design/sound/clicks.py). The viewer uses a darker material on the recessed lines and grip valleys to keep them legible from directly alongside the case.
