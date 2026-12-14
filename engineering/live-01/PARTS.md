# F1 · Service the middle cartridge

## Inputs and scope

Start at [38c5bc5](https://github.com/sylin-org/artisan-cartridge/commit/38c5bc596947f68cf1b93ea6ab5a1bb579375aad). Use the existing [solids and multiple profile sections](../return-01/README.md) as the dimensional reference. The [long floor](../long-floor/README.md), [TWIN rear plate](../twin-01/README.md), [side ribbons](../delta-front/README.md) and [front service sequence](../../docs/adr/proposed-f1-front-service.md) take precedence over the illustrative [Graphite](../../docs/design/family/graphite.png) and [TWIN](../../docs/design/family/twin.png) views. The two outer cases are service fixtures, with the central unit accessible only from the front. Work in millimetres, X right as viewed from the front, Y toward rear, Z upward. Z = 0 on the lower bearing face of the middle shell.

## Load path and moving groups

| Group | Components | Intended constraint |
|---|---|---|
| Fixed | Three 40 mm pitch monobloc shells, outer blank fronts and floors, two pairs of side ribbons | Compression crosses the side lands. Locators register the shells. The ribbon pairs span both seams. Keep all neighbors still. |
| Tray | 216 mm deck with TWIN supports, integral backplate and grip, boards, sockets, two flags and two inert power paths | Slide on guides toward the front up to 232 mm. Assume external support once pulled. |
| Nose | 36 mm front with 8 × 8 lower return, passive trim and guide openings | Slide straight forward 82 mm with both catches released. A hand can then carry it 236 mm left. |
| Left and right | Mirrored bolts with through-windows and exterior thumb pieces | Each travels 7 mm sideways, independently. Each moves with the nose after release. |

## Mechanism proposal

A transverse bolt on each side carries an outward tongue into the wall at Y = 28–33 and a downward pin into the deck at Y = 22. The pin follows an L-shaped slot cut from the deck's front edge. Extend the straight leg 4 mm past the turn to let a short-seated deck reach the closed face. Moving the bolt outwards from |X| = 82 to 89 turns the corner into the locking branch. The outward tongue resists fascia pull. The pin limits fore and aft movement of the fitted tray. With no tray present the wall latch can still engage.

The original bolt-mounted color could give a false impression of a loaded bay. In the revised experiment each bolt acts as a shutter. The caddy carries both marks. Check that a level line through each window center reaches the flag at full travel, meets the shutter on release and finds no flag in an empty bay. Measure when the center first appears. Probe over-insertion with and without guide ends. Keep the old tongue and runner corner interference probes alongside the revised geometry.

The inclined face is a service unit for this experiment. Its trim and end finishes move with it. The control is the prior shell without the two pockets or the deck slots. Keep the independent modular cap catches, connected displays and axial ribbon catches as separate experiments. No changes to the released interfaces are implied.

## Falsifiable checks before building

1. All assembled pairs must have zero positive-volume overlap. Check cluster travel in the service sequence above and its inverse. Test overtravel and clearances at the parked corner. Verify both shell seams and the installed rear plate through the opening.
2. Each bolt alone must block a 1 mm front withdrawal. With both bolts retracted withdrawal must clear. The nose in place must prevent a full caddy pull. At 4 mm short of home, the retracted nose can close but the pins must block either bolt. Sample guide float in both directions.
3. Move the TWIN parts together. Reopen exchange solids, check closed meshes and compare the Blender motion against the same recorded offsets. Repeating the browser sequence must return the parts to their starting positions. Test deliberate failed moves as well as normal service.
4. This is a rigid motion and packaging study. It leaves latch return force, detents, fasteners, material behavior, physical tolerances, cable flex, cooling and load ratings unresolved.
