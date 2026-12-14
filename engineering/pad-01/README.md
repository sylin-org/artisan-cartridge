# F1 · How short can the cap tab be?

[Try the five-rib version](Pad19.html) · [See the whole case](Pad19.png) · [Download the revision kit](Pads.zip)

[![Pressure tabs in the same side elevation. Nine ribs above, five in the middle, three below.](Pads.png)](Pads.png)

Read from the top down. The original 31 mm pad, a 19 mm pad and a 13 mm pad share the rear edge next to the engraved diagonals. This is a comparison fixture. The [operating model](Pad19.html) uses the five-rib version on both sides of the middle bay.

## Recommendation

Try the **19 × 12 mm pad with five ribs and a 0.8 mm bevel**. It leaves 12 mm more uninterrupted cap ahead of the pad. The hook shoulder, 2 mm squeeze, ribbon lettering and engraved lines stay where they were. The shortened designs also tuck the connecting stem under the rear edge of the opening. The comparison uses the [previous cap](../line-01/README.md) as the control.

| Pad length | Ribs | Mouth bevel | Fore/aft allowance | Vertical allowance along the rake |
|---|---:|---:|---:|---:|
| 31 mm | 9 | Original | ≥9.4 mm | 0.68 mm |
| 19 mm | 5 | None | 3.3 mm | 0.68 mm |
| 19 mm | 5 | 0.8 mm | 4.1 mm | 1.48 mm |
| 13 mm | 3 | 0.8 mm | 1.1 mm | 1.48 mm |

Allowances are the smaller distance to rim contact in either direction, taken one axis at a time. At full press, center an 18 mm sphere on the middle rib. Shift along Y at mid-height or shift vertically while following that rib. Measure distance to the fixed cap with Open CASCADE and bracket contact with twelve bisections. This measures clearance to the rim at the crest plane. It omits finger deformation, rib valleys and approach.

All four variants accepted the centered gauge and passed both left and right hook checks. The 13 mm version struck the rim one rib off center. The beveled 19 mm version cleared at ±3 mm fore/aft and separately at ±1 mm vertical. Across eight mechanisms each check sampled nine press positions and nineteen release positions. A 1 mm pull hit each extended or partly pressed hook. An attempted 2.5 mm squeeze hit the cap. See [measurements](checks.json) and [the plan](PLAN.md).

## Design discoveries and next bets

A small bevel buys more vertical forgiveness than a longer pad. Keeping the rear edge fixed preserves the slim strip of red against the side seam. The bevel leaves only 1.4 mm along Y at that edge. Check its actual durability and the assembly path of the hidden stem before adopting this shape. A removable inner carrier could provide access for replacing the hook. The previous difficulty reaching the sides between adjacent stacks remains.

These are sampled rigid checks. The original spring, keeper and independent tray-retention questions remain open. The viewer repeats the earlier motion with the new cap and hook geometry. Only local contact and fingertip tests were rerun.

## Reproduce

Start with [dbe1ae5](https://github.com/sylin-org/artisan-cartridge/commit/dbe1ae5abd1232d03ab72500cba44f38c29c4418) and this directory. Use the [Line workbench](../line-01/README.md) environment. The script checks the previous kit, loads the wall and controls, rebuilds the local STEP/STL pairs, checks them, updates the existing Blender rig, reopens it and exercises the browser logic. Outputs go to a new dated folder in `.work/runs`. The revision kit includes the edited parts, checks, source, viewer and assembled Blender file. Unchanged dependencies stay in the repository.

```powershell
.\.venv\Scripts\python.exe -B engineering/pad-01/pads.py
.\ACS.cmd verify engineering/pad-01/Pads.zip
```
