# ACS workbench 01

**Square-ended control.** [Download the original interactive review](https://github.com/sylin-org/artisan-cartridge/raw/refs/heads/main/engineering/workbench/sample/ACS-review.html) and open it in a browser. Double-clicking [ACS.cmd](../../ACS.cmd) in the current checkout opens the [sloping front study](../delta-front/README.md) in side view. Both reviews work offline. You can leave Python and Blender closed.

[![Real CAD geometry rendered in Blender. Two graphite shells joined by side ribbons, with a red floor pulled forward from the upper bay.](sample/ACS-review.png)](sample/ACS-review.html)

1. Choose **Monobloc** and **Front**. Look through the opening. The two side walls are part of the roof.
2. Choose **Stack** and **Side**. Slide both ribbons backward to expose the grooves that connect adjacent cartridges.
3. Choose **Floor** and **3D**. Move the grip past the short roof and switch between **40 mm** and **50 mm**. The camera stays put. Each version uses its own exported surfaces.

Useful feedback can be as simple as “in the 40 mm side view, my thumb would hit the leading edge.” The designer can then turn that observation into a dimension and a test. Keep the critique in terms of what you want to do with your hands.

## Who does what

You set the goals, judge appearance and handling, and bring measurements from hardware you can touch. The engineering partner owns the parameters, CAD edits, interference checks, exports and review scenes. We will review a working assembly together before choosing a design to fabricate.

| Need | Use |
|---|---|
| Compare or explain a change | The offline review above. The on-screen controls show movement. They do not solve contact. |
| Change a mechanical dimension | [model.py](model.py) and [verify.py](verify.py). The source generates precise solids through Open CASCADE's Python bindings. |
| Inspect in a different CAD program | Open `ACS-stack.step` or a single STEP from a kit. Each part keeps its installed coordinates. |
| Inspect the motion in Blender | Open `ACS-review.blend` and scrub to frames 1, 40, 85, 130 and 160. No add-on needed. The saved mesh poses are for review. |
| Explore print orientation later | Use the individual STL files in millimetres. Check supports, material and machine profile before any print. The available files have no slicer approval. |

**Complete kits** · [50 mm](sample/ACS-kit.zip) · [40 mm](sample/ACS-kit-40.zip). Download and unzip either for the editable sources, launcher, STEP and STL parts, placed assembly, render, Blender file, single-height browser review, measurements, logs and checksums. The [open-bottom proposal](../../docs/adr/proposed-monobloc.md) covers the separate-panel option, foundation, cable drawer and fold-out KVM console.

## Rebuild on Windows

The tested stack is Windows x64, Python 3.12.14, uv 0.12.10, cadquery-ocp 8.0.1.1.0 and Blender 5.2.3 LTS. The CAD code calls the kernel directly. The high-level CadQuery package and an interactive Blender connection are unnecessary. The [version pins](requirements-win-py312.txt) cover all 14 packages. No hosted CAD account, printer or GPU is required.

For another Windows workstation, install [uv](https://docs.astral.sh/uv/getting-started/installation/) and [Blender](https://www.blender.org/download/). Run these in PowerShell from the repository root, or the extracted kit's `source` directory.

```powershell
.\ACS.cmd setup
.\ACS.cmd doctor
.\ACS.cmd build --compare --open
```

Setup uses a project-local `.venv` and cache. It attempts local packages first and can fetch missing dependencies. Use `setup --offline` with an installed 3.12 interpreter and a populated cache or package wheels in `.work/wheels`. Leave those directories out of Git. A fresh offline machine needs a copy of the dependencies.

The launcher detects Blender under Program Files or on PATH. Set `ACS_BLENDER` to a full executable path to choose a different installation. Each render runs in a fresh background process with factory settings, automatic script execution disabled, and six CPU threads. The saved file is checked by a second process. It leaves any interactive scene alone.

| Command after setup | Result |
|---|---|
| `.\ACS.cmd build --open` | Build and open the 50 mm review. |
| `.\ACS.cmd build --pitch 40` | Build the 40 mm comparison alone. |
| `.\ACS.cmd build --compare --cad-only` | Generate both heights, tests and the shared viewer without running Blender. |
| `.\ACS.cmd build --compare --front square` | Rebuild the original straight-ended control using the current checkout. The original sample kits already have this shape. |
| `.\ACS.cmd verify` | Check the 50 mm sloping front kit against its internal manifest in the current checkout. Pass a ZIP path to check another package. |

Each build gets a new timestamped directory under `.work/runs`. The launcher prints its location. Review `checks.json` for the design inputs, software versions and per-pose results. Preserve failed runs. The static example stays in place until a new one is deliberately published. Timestamps, mesh order and rendering can vary across systems. Compare dimensions, topology and the test results when rebuilding. SHA-256 identifies the exact artifacts of a single run.

## Test before calling this a development environment

Build the current open-bottom concept from source without historical parts or a network connection. The primary configuration is two identical shells on a **proposed 50 mm pitch**, two rear-inserted ribbons and one square sliding floor in the upper bay. The 40 mm alternative is a fresh run of the same new design. No master dimension or interface is approved by this study.

- Units are millimetres, X across, Y toward the rear, Z up. The nominal contact plane is Z = pitch. The front of the side walls is Y = 0. The two lower locating tabs on each wall project below the bearing plane. This is a section of a stack, with no desk base, fascia, electronics or rear plate.
- Generate five valid, single-solid parts. Write and read back five individual STEP files, an assembled STEP with five solids and five binary STL files. Require positive volumes, closed oriented mesh edges, no collapsed triangles, matching bounds to 0.05 mm, STEP volume within 0.00001 relative, mesh volume within 0.001 relative.
- Reject overlap above 0.00001 mm³ between seated solids or during the sampled axial travel of either ribbon or the tray. Demonstrate positive common volume in deliberately blocked transverse, uplift and side-shift poses. Report all positions and volumes. A blocked pose explains one constraint only.
- Produce a Blender review file and a still from the exported parts, then reopen the saved scene independently to check scale and placements. Provide a self-contained visual review without requiring CAD skills.
- This is an environment test and a shape study. No axial lock, live equipment, physical load, stiffness, cooling, print fit, storage compartment or production release is claimed. Keep failed runs and all successful files in separate output directories.

## Results

| Measurement | 40 mm | 50 mm |
|---|---:|---:|
| STEP parts read back as one valid solid each | 5/5 | 5/5 |
| Assembled STEP solids | 5 | 5 |
| STL topology, bounds and volume checks | 5/5 | 5/5 |
| Seated pairs + guided travel + deliberate probes | 10 + 96 + 13 | 10 + 96 + 13 |
| Blender placements checked after reopening | 25 | 25 |
| Above the plain deck to the underside of the roof | 31.3 mm | 41.3 mm |

For each moving part the sampled travel is 1, 10, 50, 100, 150, 200, 220 and 230 mm. The 13 other probes include a lift with the ribbons gone. Clearance above the deck excludes the grip, circuit board, mounts, cooler and air gap. The grip rises 1.7 mm above the deck at the front. The 202 mm square deck extends from Y18 to Y220. The 220 mm shell width excludes the attached ribbons. The 1.2 mm lugs have 0.45 mm nominal space below their tips in the seated pockets.

## Design discoveries and next bets

An early run produced ribbons 433 mm long on a 220 mm shell. The grip ribs were extruded by their end coordinates. Using their lengths fixed the error. An independent check now rejects any part that passes the intended rear plane. A separate fix handles an empty Boolean intersection as zero common volume before integration.

An interesting tradeoff surfaced at the stack seam. The floor starts just 1.9 mm above the next roof. Air leaving that roof through its slots would meet the tray almost immediately. Investigate offset vent paths or a local relief before treating this as a cooling solution. Measure the two guide openings during an off-center withdrawal. The test should tell us whether the roof below can lend enough support to omit a permanent transverse tie.
