# Delta • F1 front study

Each side wall runs the full depth at the bottom. Its top recedes to meet the front of the shortened roof. One straight diagonal joins those edges. The lozenge belongs to the removable fascia. The [square-ended comparison](../workbench/README.md) remains available.

[Download the offline review](https://github.com/sylin-org/artisan-cartridge/raw/refs/heads/main/engineering/delta-front/ACS-review.html) and open it in a browser, or double-click [ACS.cmd](../../ACS.cmd) in this checkout. **Monobloc → Side** marks the seam in red. Switch between 40 mm and 50 mm, then choose **Floor → 3D** and pull the grip forward.

[![Two open shells with receding front edges and the upper floor partway out. Rendered in Blender from the 50 mm CAD assembly.](ACS-review.png)](ACS-review.html)

## Acceptance criteria

Use the two pitches and coordinate system of [workbench 01](https://github.com/sylin-org/artisan-cartridge/commit/6f5736860665aa93365c84ee3304deff7dac4702). Trim the profile in side elevation on both walls. Keep the full wall thickness and the same square sliding floor. The leading ribbon ends and exterior channels must finish behind the roof break. A closed channel end should arrest a ribbon moving too far forward.

For each height require five valid solids, STEP round trips, closed meshes and all 119 original interference checks. Also check for material just behind the slope and its absence just ahead at three heights on each side. A forward-moving ribbon should meet both channel stops, while removal to the rear stays clear. A side gauge should clear the walls and parked ribbons as it moves forward with the fascia. These tests apply to rigid samples with fixed neighbors. No working latch, populated fascia or physical test is included.

## Results

| In side view | Original wall | Revised wall |
|---|---:|---:|
| Depth along the foot | 220 mm | 220 mm |
| Depth along the top | 220 mm | 198 mm |
| Depth of the roof | 198 mm | 198 mm |
| Front of seated ribbon, measured from the foot | 0 mm | 24 mm |

With the front foot at Y = 0 and the rear at Y = 220 mm, the edge follows Y = 22 × Z / pitch. Both pitches keep the same tentative 22 mm setback. That puts the edge 11 mm behind the foot at half height. The sliding deck stays 202 mm square.

Both heights passed **153 of 153** checks each. The 119 original checks are joined by 12 probes across the two wall edges, 8 ribbon stop probes and 14 fascia gauge probes. The gauges had 0.6 mm nominal clearance along Y. They cleared at 0, 2 and 26 mm of withdrawal and hit the shell when pushed 0.8 mm too far in. Each kit passed all five part exchanges and mesh checks. The assembly STEP contained five solids. Blender reopened each scene and verified five objects at five poses.

**Complete kits** · [50 mm](ACS-kit.zip) · [40 mm](ACS-kit-40.zip). Each includes source, CAD, meshes, a Blender scene, browser review, logs, checks and hashes. Follow the [workbench setup](../workbench/README.md#rebuild-on-windows), then run `.\ACS.cmd build --compare`. Add `--front square` in the current checkout to reproduce the control.

## Design discoveries and next bets

Closing the channel at Y = 23.2 mm leaves 0.8 mm of forward travel for the ribbon. The stop keeps its nose behind the seam, even with the fascia off. The ribbon can still slide out the back. Test a replaceable rear catch separately.

The next useful prototype is a pair of end caps joined by a plain front. Pull it off a middle bay, then take hold of the floor without disturbing either neighbor. Judge finger room and the silhouette together before fixing the setback.
