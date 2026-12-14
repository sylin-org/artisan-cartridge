# F1 · The lower chamfer

The short face that turns under the nose in [Graphite](../../docs/design/family/graphite.png) and [ORBIT](../../docs/design/family/orbit.png) was missing from the [previous depth study](../deep-front/README.md). Keep that study at [abee7e7](https://github.com/sylin-org/artisan-cartridge/commit/abee7e75ce06d8595c7e3cd5c6b71376b0fbd115) as a control. This experiment changes only the removable front. The walls still end in a single diagonal. The caddy, grip, board and cable stay where they were.

[Download the offline section review](https://github.com/sylin-org/artisan-cartridge/raw/refs/heads/main/engineering/return-01/Return.html) and open it in a browser. Leave **Original outline** on. Switch from **Keep face** to **Keep depth**. Watch the upper face and the amber display move forward as the short lower face turns back under the grip.

[![Blender view of the 40 mm shell with the same-depth fascia. The chamfer continues around the vermilion end.](Nose.png)](Return.html)

The rendering uses the exported shell, floor and one continuous fascia. The red end is a material study. Separate end caps, latches and controls remain to be designed.

## Test plan

At both pitches compare the original 36 mm projection with three ways of adding an 8 mm rise and an 8 mm return. First trim the existing corner, then hold the foremost point fixed, then hold the corner on the underside fixed. These dimensions are hypotheses. Keep the upper face parallel to its original orientation and move the display with it.

- Measure gross cavity change between the underside of the top return and the top of the lower lip across the 196 mm inner span. Compare the solid volume integral with the section calculation. Check that the same-depth variant keeps the original minimum Y and gains room at the display.
- Retest the previous display, Ø6 cable, 10 mm plug and payload gauges. Check the lower neighbor during withdrawal. Try the 18 mm round gauge over the ribbed grip after the fascia comes off.
- Keep rejected geometries and check STEP readback and closed meshes. Use inert gauges only. This experiment makes no claims about actual component fit, latching, hand comfort or printing.

## Results

| 40 mm pitch | Change in total depth | Inclined face moves forward | Gross cavity change | Display to board | Display to cable |
|---|---:|---:|---:|---:|---:|
| Original | 0 mm | 0 mm | 0 cm³ | 13.44 mm | 6.46 mm |
| Keep face | −4.4 mm | 0 mm | −7.9 cm³ | 13.44 mm | 6.46 mm |
| **Keep depth** | **0 mm** | **4.4 mm** | **+23.5 cm³** | **17.84 mm** | **10.32 mm** |
| Keep foot | +8 mm | 12.4 mm | +80.6 cm³ | 25.84 mm | 17.33 mm |

With **Keep depth**, the leading edge rises from Z = 0.4 to 8.4 at the same Y position. The corner on the underside moves 8 mm toward the shell. The lower pocket gets smaller. Most of the front gains space because the face above the bend moves forward by 8 × 22 / pitch. At 50 mm pitch this is 3.52 mm of advance and 24.7 cm³ of added cavity. The original 36 mm projection was a nominal dimension at Z = 0. This comparison holds the actual foremost point of the solid fixed.

The gross volume calculation closes the open back at Y = 21.2. It spans X = −98 to 98 and Z = 1.2 to pitch − 2.4. The added area in side view equals the face advance times the clear height, less a triangle with height 7.2 and base 7.2 × (1 + 22 / pitch). The independent solid volume differences agree. The volume excludes the solid end cheeks and precedes any allowance for internals. The chamfer has 2.4 mm horizontal thickness, approximately 1.70 mm normal to the bevel.

The board margin is horizontal at Z = 31.2. The cable margin runs perpendicular to the back of the 10 mm display gauge, to the surface of the Ø6 mm cable gauge. Clearance under the deck at the lip remains 0.7 mm. The 8 mm side passage still blocks the 10 mm plug.

## Design discoveries and next bets

Use **Keep depth** for the next front fixture. It preserves the stack silhouette in plan and gives more space to the display and its harness. The adjacent lower fascia leaves only 2.3 mm between its top return and the underside of the seated grip. The 18 mm gauge reaches the ribs from the front and above. It collides with the lower front when placed underneath. Try the bevel as a touch surface for releasing the fascia, with the ribbed pad dedicated to pulling the tray once the front is clear.

## Reproduce

The [kit](ACS-kit.zip) includes source, STEP assemblies, geometry and volume witnesses, STL meshes, render, sections, results, logs and hashes. The cavity witnesses measure empty space. Do not treat them as printable parts. All 920 checks matched the expected outcomes across eight models. They include deliberate obstructions, sampled disconnected motion and dimensional checks. Common volume greater than 0.00001 mm³ counts as interference. All 30 individual parts and witnesses passed exchange checks. Each assembly reopened with six solids.

Follow the [workbench setup](../workbench/README.md#rebuild-on-windows) from the checkout or the extracted kit's `source` directory, then run `.\.venv\Scripts\python.exe engineering\return-01\build.py`. Blender renders the 40 mm same-depth option. With Node installed the script also tests all eight viewer states against the exported sections. Browser typography remains untested. Verify the recorded archive with `.\ACS.cmd verify engineering\return-01\ACS-kit.zip` in the checkout.
