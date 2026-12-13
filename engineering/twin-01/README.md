# TWIN 01 · Two computers on one floor

The [approved side profile](../delta-front/README.md) stays in place. This experiment changes just the payload and the rear of the caddy. The [original floor](https://github.com/sylin-org/artisan-cartridge/commit/ce01f14c6f6cba113ac1abd81113411c1d994eb8) is the control. Use the same 202 mm square deck, runner section, front pad, roof and shell for both 40 and 50 mm pitches.

[Download the offline review](https://github.com/sylin-org/artisan-cartridge/raw/refs/heads/main/engineering/twin-01/Twin.html) and open it in a browser. Start with **Bare caddy**, switch to **Rear ports** and finish with **Withdrawal**. The 40 mm shell stays fixed while both computers and their backplate move.

[![Blender render of the CAD assembly from behind. Two green board outlines share one red tray. Amber paths connect the side power inputs to the back.](Twin.png)](Twin.html)

The raised line under each group connects its power opening to its Ethernet and USB ports. Feel for one bar on A and two on B. The three narrow ribs at each outer edge are push surfaces. Braces carry them down toward the guides. The broad open area at the front leaves room to explore controls and harnesses.

## Before building

One Raspberry Pi 4 Model B profile should place four supports, three rear connector groups and one side-facing power input per board. Both A and B use that profile. Give each input a separate trial route to the back. A and B are named from the front. A appears on the right when looking at the rear. Keep a clear push area next to each guide.

Measure in millimetres from the front foot at the shell centreline and the lower bearing plane. X runs right as seen from the front, Y rearwards, Z up. For the board, use the front corner on the GPIO side and the PCB underside. Both boards face the same way.

## Acceptance criteria

- Preserve the control floor, with additions above its top. Use the existing guide clearance of 0.30 mm. Check the entire carrier, including the I/O wall, in a single bay at both heights. Sample front extraction with the power links aboard and external plugs removed. Reject protruding side flanges, excessive height and a one-millimetre sideways error.
- Use exact solids, STEP readback and closed, consistently wound STL meshes. Check seated pairs and probe all holes and openings. Reject a shifted connector gauge and an unperforated panel. Check a straight vertical installation against a two-step approach before considering the caddy serviceable.
- Test in a rigid nominal model only. Housing widths, connector heights relative to the PCB, power lead, support dimensions and openings are hypotheses. Check a larger plug as a failure case. No manufactured fits, screws, energized hardware, retention or thermal performance are qualified.

## How the pattern works

The [board profile](pi4b.json) supplies the mounting and I/O locations together. Move a station and its supports, sockets, openings and cable route follow. The generator targets this pair of Pi boards. A new connector type or a different board arrangement needs matching geometry and independent tests. Keep the [Wyse 5070](wyse-5070.md) on the measurement list.

| Feature | Reference or assumption |
|---|---|
| Rotated outline and mounting pattern | 56 × 85 mm with R3 corners. Four Ø2.7 holes at X 3.5 and 52.5 crossed with Y 3.5 and 61.5. |
| Native connectors | Rear USB pairs at local X 9 and 27, Ethernet at X 45.75. USB-C faces right at local Y 11.2. |
| Trial placements | A starts at X −85, B at X 1.5. Both start at Y 132 and Z 11.2. Trial PCB thickness 1.6 and rear overhang 3. |
| Trial support | Eight Ø5.8 bosses, each 6.5 high with a blind Ø2 pilot. Donor attachment still needs a choice of fastener and an underside survey. |
| Trial I/O wall | Y 217.6 to 219.3, Z 4.7 to 33.8, width 188. Raised details end at Y 220. Add 0.8 per side around each housing. The narrowest web within a bank is 2.45 mm. |
| Trial power route | Plug ends 12 mm from the PCB edge. A Ø4.2 cable turns through a 10 mm centreline radius to an 11 × 6 rear socket envelope. |

Source dimensions come from the [Raspberry Pi 4 Model B mechanical drawing](https://datasheets.raspberrypi.com/rpi4/raspberry-pi-4-mechanical-drawing.pdf) and [datasheet, page 8](https://datasheets.raspberrypi.com/rpi4/raspberry-pi-4-datasheet.pdf#page=8). These are reference drawings. Verify the exact board revision, thickness, housing sizes, heights and projections. The socket cavities are schematic. The board outlines omit most components, including the cooler, underside, GPIO, display and audio connections. The gold shapes reserve space only. Socket attachment, plug handling, signal and power integrity, bend limits and strain relief remain open.

## What passed

The [kit](ACS-kit.zip) contains the raw measurements in `checks.json`. All **680** checks matched their expected results. These comprise 585 clear positions, 75 expected intersections including control probes, and 20 dimensions. Common volume above 0.00001 mm³ counts as interference. All 16 individual solids passed STEP readback and closed mesh checks. Each placed assembly reopened with 14 solids.

| Experiment | Result |
|---|---|
| Withdraw the full assembly in a single fixed shell | Clear at 0, 1, 5, 22, 50, 100, 132, 175, 198, 216, 220 and 232 mm of travel in each pitch. Nominal clearance above the plate is 2.2 mm at 40 and 12.2 mm at 50. |
| Offset the deck in X or Z | ±0.2 mm clear, ±1 mm blocked. |
| Offset each housing gauge through the wall in X or Z | ±0.6 mm clear, ±1 mm blocked. |
| Lower either board directly at its seated Y | The USB housing intersects the plate at 8 mm above its seat. With the board 5 mm forward, lowering first and then sliding rearwards clears all sampled poses. |
| Extend A's power plug straight out to 34 mm from the PCB | The trial body overlaps board B by 67.2 mm³. The compact turn clears the simplified board. |

These are discrete nominal tests of rigid bodies. A hand, connected external cables, manufacturing errors, stack loading, fastening and heat are outside the experiment. The rear panel and mounting pilots have no retention qualification. No powered operation, physical fit or print approval is implied.

## Design discoveries and next bets

The nearest power inlet can belong to the other computer. That observation prompted the raised line and tactile identifiers. Carry the same identifiers onto the corresponding front controls. Try reaching around an unpowered stack and finding A without looking.

Make a short rear strip before committing a whole floor. Include A's power feed, B's adjacent USB pair and a sample of the tactile marks. Verify a real plug turn, socket retention and rear access. The one-piece plate keeps the moving assembly simple but forces a two-step board installation. A removable insert becomes worthwhile if measured components obstruct that slide.

## Reproduce

Unzip [ACS-kit.zip](ACS-kit.zip) for the assembly STEP files, control, individual parts, scene inputs, review, render, source, test data and SHA-256 manifest. The two assembly files use the same caddy. The 40 mm shell is named `shell`, the other `shell-50`. The source includes the pinned [workbench](../workbench/README.md#rebuild-on-windows) environment. From the checkout or extracted `source` folder on Windows run

```powershell
.\ACS.cmd setup
.\.venv\Scripts\python.exe engineering\twin-01\build.py
```

Each run writes to a new directory under `.work/runs`. The build runs the viewer regression if Node is available. The recorded build used Node 26.12.1, Python 3.12.14 and Blender 5.2.3 LTS. The 11-frame viewer test checks port order, camera controls, the fixed shell and a reversible pull. It does not assess browser font layout. Verify a kit from the checkout with `.\ACS.cmd verify engineering\twin-01\ACS-kit.zip`.
