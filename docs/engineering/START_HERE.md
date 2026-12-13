# Engineering ACS

[Project](../../README.md) · [First assignment](CODEX_FIRST_TASK.md) · [Backlog](BACKLOG.md) · [Validation](VALIDATION.md) · [Agent instructions](../../AGENTS.md)

Start with the [current design notebook](../design/family/README.md). It explains why a simple switch and two independently controlled computers can share a shell. [Genesis](../design/GENESIS.md) covers the design language, click and bump, replaceable wear parts and first experiments. Open [ACS-Genesis.html](../design/ACS-Genesis.html) locally for an offline critique of the original studies.

## Start at the workbench

The [development environment](../../engineering/workbench/README.md) builds a self-contained F1 study in Python and Open CASCADE. Blender provides the studio view. A local browser provides direct inspection and a 40 vs 50 mm comparison. The [open-bottom proposal](../adr/proposed-monobloc.md) records the questions this model can answer. Start here for new work. The older joinery sketches are optional historical references.

## First Contact

The first physical scope is F1 / W1 / H1 / D1 at a nominal 40 mm vertical pitch. Start with inert coupons. Keep H2 and repeated caddies in mind when choosing datums. The first donor candidate is the standard Dell Wyse 5070. Measure the actual board before making a fit claim. Use the [donor worksheet](../design/DONOR.md).

The [front-service proposal](../adr/proposed-f1-front-service.md) describes the creator's revised direction. Compare a square floor, shorter roof and forward pull against the earlier square roof and rear service. Preserve the three-piece front, broad structural side bearing and clearance beneath the locating lugs in both studies. Record any interface decision explicitly. An illustration cannot determine a dimension.

For ACS-040, the [shared fascia proposal](../adr/proposed-f1-fascia-interface.md) compares a one-piece front with independently pluggable caps and an ultrawide display. Use the same shell fixture and release path.

## Reference material

The [engineering archive](https://github.com/sylin-org/artisan-cartridge-system/tree/48c563a9c4f855c2029a17d9ff384e2adf9c1088) is a separate reference. Consult the parts relevant to the work. A checkout is optional. No history merge is required.

| Question | Original evidence and intent |
|---|---|
| What fits together? | [Project bible][bible] · [Modules][modules] · [Compatibility][compat] · [Reference design][design] |
| Which decisions have changed? | [Architecture decisions][adr] · [Roadmap][roadmap] |
| What does the accepted silhouette look like? | [S01-F01 form study][s01] · [CAD-derived views][views] |
| Where are the previous rail trials? | [S02-A First Contact][s02] · [Segmented archive][parts] |

## When reproducing a previous result

Use the linked files or a separate checkout of the archive. If you need the full S02-A inputs, the following commands run from this repository's root in PowerShell. Choose a fresh directory under `.work`. The reconstruction script verifies the archived parts and writes the ZIP alongside them in that scratch checkout.

```powershell
git clone --no-checkout https://github.com/sylin-org/artisan-cartridge-system.git .work/reference
git -C .work/reference checkout --detach 48c563a9c4f855c2029a17d9ff384e2adf9c1088
python .work/reference/engineering/s02-first-contact/artifacts/reconstruct.py
python -m zipfile -e .work/reference/engineering/s02-first-contact/artifacts/ACS_S02_First_Contact.zip .work/s02-a
```

For a rebuild, isolate dependencies in a virtual environment. The pilot used CadQuery 2.8.0, Shapely, VTK and Pillow. See the [original requirements][requirements] and record the versions actually used. Locate the extracted directory containing `build.py`, `accessory.py` and `render.py`. Work on a copy, in that order. Rendering needs a working offscreen/OpenGL setup. Keep the unmodified archive and failed results. Record missing inputs or failed dependencies against the particular comparison they block.

## New work

Keep new experiments here under `engineering/<revision>/`. Name the exact inputs and expected result before building. The S02-B comparison begins with the corner and the contact between two sides. A short successful print earns a full-length test. Record measurements, uncertainty, rejected variants and what you would change next. Keep physical qualification separate from inspection and simulation.

[bible]: https://github.com/sylin-org/artisan-cartridge-system/blob/48c563a9c4f855c2029a17d9ff384e2adf9c1088/docs/PROJECT_BIBLE.md
[modules]: https://github.com/sylin-org/artisan-cartridge-system/blob/48c563a9c4f855c2029a17d9ff384e2adf9c1088/docs/specifications/MODULES.md
[compat]: https://github.com/sylin-org/artisan-cartridge-system/blob/48c563a9c4f855c2029a17d9ff384e2adf9c1088/docs/specifications/COMPATIBILITY.md
[design]: https://github.com/sylin-org/artisan-cartridge-system/blob/48c563a9c4f855c2029a17d9ff384e2adf9c1088/docs/specifications/REFERENCE_DESIGN.md
[adr]: https://github.com/sylin-org/artisan-cartridge-system/blob/48c563a9c4f855c2029a17d9ff384e2adf9c1088/docs/adr/README.md
[roadmap]: https://github.com/sylin-org/artisan-cartridge-system/blob/48c563a9c4f855c2029a17d9ff384e2adf9c1088/ROADMAP.md
[s01]: https://github.com/sylin-org/artisan-cartridge-system/blob/48c563a9c4f855c2029a17d9ff384e2adf9c1088/engineering/s01-f01/README.md
[views]: https://github.com/sylin-org/artisan-cartridge-system/blob/48c563a9c4f855c2029a17d9ff384e2adf9c1088/reference/cad-derived/s01-f01/README.md
[s02]: https://github.com/sylin-org/artisan-cartridge-system/blob/48c563a9c4f855c2029a17d9ff384e2adf9c1088/engineering/s02-first-contact/README.md
[parts]: https://github.com/sylin-org/artisan-cartridge-system/tree/48c563a9c4f855c2029a17d9ff384e2adf9c1088/engineering/s02-first-contact/artifacts
[requirements]: https://github.com/sylin-org/artisan-cartridge-system/blob/48c563a9c4f855c2029a17d9ff384e2adf9c1088/engineering/s02-first-contact/requirements.txt
