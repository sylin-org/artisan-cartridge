# F1 · Space behind the fascia

[Graphite](../../docs/design/family/graphite.png) and [ORBIT](../../docs/design/family/orbit.png) show a substantial horizontal return between the face and the roof seam. Treat it as design intent. No dimensions come from image pixels. The [long floor experiment](../long-floor/README.md) at [398ac0a](https://github.com/sylin-org/artisan-cartridge/commit/398ac0a2cbc3451d8996d8d3748acaa3ce43a65f) used a provisional 20 mm projection.

[Download the offline review](https://github.com/sylin-org/artisan-cartridge/raw/refs/heads/main/engineering/deep-front/Fascia.html) and open it in a browser. Compare 28 and 36 mm in the 40 mm bay. Switch on **Test 10 mm plug** and follow the route around the corner. Both views come from cuts through the exported solids.

[![Side and plan cuts of the 36 mm front. A cable gauge passes behind the display and turns beside the board.](Fascia.png)](Fascia.html)

## Test plan

Keep the shell, diagonal seam, 216 mm deck, 210 × 180 × 20 mm payload gauge and rear position fixed. Compare projections of 20, 28, 30, 36 and 40 mm in each of the 40 and 50 mm bays. Increase only the front volume, with the same face angle at each pitch. Use the same 2.4 mm skin and 10 mm display gauge measured along Y. Add a top return, bottom lip and side closures to bound the space. The closures reserve volume for the caps. They have no live latches.

- Measure horizontal space at the upper front of the board envelope. Reject an overlap with the display or grip.
- Sweep a Ø6 mm clearance tube across the back of the display at Y = −4, Z = 16. Turn 90° on a 10 mm centreline radius at X = 84 to finish at X = 94 in the right side lane. Test a hypothetical 10 mm plug separately. These are arbitrary comparison gauges, without a selected cable, connector or bend rating.
- Compare solid intersections with independent calculations, check exchange and section views, and test front removal with the cable detached. Keep the lower fascia in place. A complete connected service motion with a real flexible lead remains open.

## Results

Projection is measured forward from the shell foot to the face line extrapolated to Z = 0. With the long caddy, the board gauge begins at Y = 7 and rises to Z = 31.2. The table shows horizontal display clearance at that corner and radial clearance to the cable. All values are in millimetres. Both gauges have to clear.

| Projection | Nominal total depth | 40 board | 40 cable | 50 board | 50 cable |
|---:|---:|---:|---:|---:|---:|
| 20 | 240 | Clash | Clash | 0.87 | Clash |
| 28 | 248 | 5.44 | Clash | 8.87 | 1.17 |
| 30 | 250 | 7.44 | 1.21 | 10.87 | 3.00 |
| **36** | **256** | **13.44** | **6.46** | **16.87** | **8.50** |
| 40 | 260 | 17.44 | 9.97 | 20.87 | 12.16 |

At a given pitch the slope is 22 / pitch. The rear display plane follows Y = −projection + 12.4 + slope × Z. For the cable, measure perpendicular to that plane at its centreline and subtract the 3 mm radius. The display ends at X = 75, before the turn. At X = 94 the lane is bounded by the payload at X = 90 and the wall at X = 98. Moving the lead 1.2 mm either way produces an interference.

Seven combinations cleared both gauges. The three rejected assemblies remain in the kit with `clash` in their names. In all ten cases the separate 10 mm plug gauge, centred and held in the modeled orientation, intersects both the payload and the wall. The girth of a cable alone cannot determine an installation sequence.

## Design discoveries and next bets

Use **36 mm** for the next display fixture. It adds 16 mm to the shallow study and leaves room to try a connector or service loop. A passive blank can use a shorter projection with the same shell seam. Equal projections give an aligned stack. The integral side closures are placeholders for lozenge caps and their attachments. The sketch retains a 0.7 mm nominal gap under the deck at the lip. That vertical gap stays the same as the front gets deeper.

Put a disconnect near the inside of one end cap, reachable from the front at the [supported service stop](../../docs/adr/proposed-f1-fascia-interface.md). Try an open channel on the caddy so a terminated cable can drop in before insertion. Keep the connector out of the narrow run and the release path away from the ribbed grip. Test the actual plug, strain relief, slack at the stop and bend through closure with a disconnected harness. No harness retention, continuous flex, fasteners, latch, load, airflow or print fit is established here.

## Reproduce

The [CAD kit](ACS-kit.zip) includes 26 STEP and mesh part exchanges, ten six-solid assembly exports, source, the offline review, checks and a SHA-256 manifest. All 960 checks matched the expected outcomes. Each combination includes seven sampled removal offsets of 0, 1, 3, 8, 16, 32 and 55 mm with the cable gauge fixed, and a separate tray pull with the upper fascia removed. The wire represents reserved space. The plug is a separate negative test. Overlap above 0.00001 mm³ counts as interference. The Node test exercised 20 control states. Browser typography is unverified.

After [workbench setup](../workbench/README.md#rebuild-on-windows) in a checkout or the extracted kit's `source` folder, run `.\.venv\Scripts\python.exe engineering\deep-front\make.py`. A fresh directory under `.work/runs` holds the result. Use `.\ACS.cmd verify engineering\deep-front\ACS-kit.zip` in the checkout to check the recorded archive.
