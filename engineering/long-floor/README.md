# F1 · Can the grip live inside the fascia?

The [sloping shell](../delta-front/README.md) and [TWIN](../twin-01/README.md) at [a3b6d4c](https://github.com/sylin-org/artisan-cartridge/commit/a3b6d4cdd56df027f423c0f4003c025ae1bb10ab) are the controls. Only deck length and grip position change. The accepted square caddy remains available. This trial assumes the fascia comes off before the tray moves.

[Download the interactive section](https://github.com/sylin-org/artisan-cartridge/raw/refs/heads/main/engineering/long-floor/Grip.html) and open it in a browser. Choose **Grip exposed** to see the contact point. Return to **Closed** and change the display to 10 mm to find the collision. The diagram uses centre cuts through the STEP solids. The 18 mm circle is a clearance gauge.

[![The grip nested below the display and exposed after fascia removal. The ribbed pad ends 34 mm ahead of the roof.](Grip.png)](Grip.html)

## Test plan

In millimetres, Y starts at the front foot and increases to 220 at the back. Z starts at the bearing plane. X = 0 cuts the centre of the grip. Compare deck starts at Y = 18 and Y = 4 for both 40 and 50 mm pitch. Keep the full 202 mm width, guides and rear plane. Move the complete grip and all five ribs forward with the leading edge.

- Check actual guide engagement at the front of the loaded section, rear position, width and full pull. Offset the moving deck by ±0.2 and ±1 mm to check clearance and interference.
- Represent a long payload by a 180 mm wide box, from 3 mm behind the deck start to Y = 217, between Z = 11.2 and 31.2. Check the fixed rear plate, insertion and extraction without any cables.
- Fit a trial inclined front across the middle of the bay with 6 or 10 mm of display space. Sweep the fascia forward first. Reject a lip that reaches into the floor and a cover too shallow for the grip. Keep the lower neighbor in place.
- After removal, try an 18 mm round gauge from the front onto the middle rib. Check for solid material just below it and try the same gauge under the pad. This tests geometric access only. No hand measurements, load, latch, operating force, printing or powered device tests are assumed.

## Results

| Dimension in mm | Square | Extended |
|---|---:|---:|
| Bearing deck, width × length | 202 × 202 | 202 × 216 |
| Deck start | 18 | 4 |
| Grip nose | 2 | −12 |
| Grip nose to roof front | 20 | 34 |
| Length of trial payload with 3 mm end margins | 196 | 210 |
| Part length including grip | 218 | 232 |

At the top of the guide slot, Z = 5 mm, the front slope meets the wall at Y = 2.75 for 40 mm pitch and 2.2 for 50 mm. The proposed deck starts 1.25 or 1.8 mm behind that point. The guides still use the control width. An extra 14 mm of floor now supports the front of the payload.

The fascia gauge has an inclined outer face at Y = −20 + 22 × Z / pitch with 2.4 mm wall thickness measured along Y. The lower lip stops at Z = 1.2, leaving 0.7 mm below the seated deck. The display gauge starts at Z = 10. The table gives horizontal clearance at the payload's upper front edge, Z = 31.2. Negative clearance means the display intrudes. The gauges occupy the middle of the bay and omit the end caps, clips, front controls, wiring and actual display components.

| Pitch and display depth | Square | Extended |
|---|---:|---:|
| 40 mm, 6 mm | 15.44 mm | 1.44 mm |
| 40 mm, 10 mm | 11.44 mm | **−2.56 mm** |
| 50 mm, 6 mm | 18.87 mm | 4.87 mm |
| 50 mm, 10 mm | 14.87 mm | 0.87 mm |

All 860 numerical checks matched their expectations across four combinations, including the deliberate collisions. STEP readback, volume, bounds and mesh checks passed for 17 parts. Each of the four seated assembly files contains seven solids with the shallow display. The [kit](ACS-kit.zip) records exact pose samples, results and software versions in `checks.json`. The overlap threshold is 0.00001 mm³. The long box reserves space for components, without any mounting hardware or leads. These trials check straight translations with fixed neighbors, without loads or print variation.

## Design discoveries and next bets

**Leave a low pocket for the grip.** Its projection beyond the deck stays 16 mm. The extra space comes from moving it away from the roof. The round gauge can reach the middle rib from the front at both lengths. A straight approach from underneath runs into the next fascia. An initial check incorrectly expected the original gauge to hit the lower roof at the contact position. It measured zero overlap. Its far edge reaches only Y = 20.15, while the roof starts at 22. A new control moves the gauge 5 mm deeper to demonstrate the obstruction. Try a short inert stack section to compare reach, purchase and actual pull force.

**Record component heights near the front.** The 40 mm bay with a 10 mm display needs the first 2.56 mm of the long payload relieved at its full height, before adding manufacturing allowances. A low PCB edge may still fit there. Record the first tall component in each donor profile. Keep the square option for deeper fronts and check the 232 mm part plus brim against the target bed before slicing.

## Reproduce

Use the [workbench setup](../workbench/README.md#rebuild-on-windows) in the checkout or the extracted kit's `source` directory. Run `.\.venv\Scripts\python.exe engineering\long-floor\build.py`. The script creates a fresh directory under `.work/runs`. With Node installed it also checks the 24 viewer states. This verifies the controls and section data, leaving browser typography untested. Use `.\ACS.cmd verify engineering\long-floor\ACS-kit.zip` in the checkout to verify the sample manifest.
