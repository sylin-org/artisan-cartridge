# ACS engineering onboarding

## 0. Import the original engineering history (blocking)

New repository: `sylin-org/artisan-cartridge`. Original repository: `sylin-org/artisan-cartridge-system`, retained unchanged. Pin source commit `48c563a9c4f855c2029a17d9ff384e2adf9c1088`, tree `895178ed0fc8e445d08b34dab8508e6cbc81f0fa`. Source tree has 239 files and 21,092,311 bytes of blobs, including segmented exact CAD archives. These counts come from the Git tree; they are not a local rebuild.

In a clean local clone of the **new** repository:

```powershell
git clone https://github.com/sylin-org/artisan-cartridge.git
cd artisan-cartridge
python tools/import_legacy.py
git log --graph --oneline -8
git status
```

The helper fetches the exact pinned commit, checks its tree, merges the two histories, resolves only the known unmodified bootstrap README, verifies every legacy path's Git object and mode against the staged result, preserves bootstrap files, and commits locally. It never pushes. Review and push to the authorized branch; in a Codex PR workflow keep the task branch. If network or Git identity is unavailable, report it and stop rather than recreating missing CAD. The import is not complete merely because the new repo has these instructions.

After import, add a small link to these engineering instructions from the restored README. Keep the original repo and history intact. Do not include unrelated personal hardware sale information in the public project.

## 1. Read the design, not just the last chat

The agent contract is at the root. Read the project bible, specs, ADRs, roadmap, S01-F01 and S02-A evidence. The current visual baseline is S01-F01; the S02-A coupons are a separate structural experiment. Inconsistencies between their widths are known and must not be silently resolved.

The next priority is **F1-only First Contact refinement (S02-B)**. H2/multiplier variants remain architectural constraints and future tests, not scope for the first physical build. The donor target is the standard Dell Wyse 5070; measurements have not been supplied. A neutral inert payload and a measurement template are acceptable while waiting for them.

## 2. Reproduce without modifying archived evidence

Use an isolated Python environment and check available interpreter/wheels rather than assuming platform compatibility. S02 uses CadQuery 2.8.0, Shapely, VTK and Pillow; dependencies beyond CadQuery were not fully pinned in the original pilot. Record versions actually used.

From repository root:

```powershell
python -m venv .venv
.\.venv\Scripts\python.exe -m pip install -r engineering/s02-first-contact/requirements.txt
python engineering/s02-first-contact/artifacts/reconstruct.py
python -m zipfile -e engineering/s02-first-contact/artifacts/ACS_S02_First_Contact.zip .work/s02-a
```

Inspect the extracted layout; the original archive contains all 113 retained files and the imported exact S01 right endcap STEP. In the extracted directory containing build.py, accessory.py and render.py, use the virtual environment's Python to run build.py, then accessory.py, then render.py. Run rendering only with working VTK offscreen/OpenGL support. Record actual outputs and errors. Do not execute rejected archival scripts over active results. The S01 archive has its own reconstruct.py if additional exact input is needed.

A clean import verifies provenance; a rerun verifies reproducibility; a physical coupon verifies neither by itself. Keep those gates distinct.

## 3. Develop

Read BACKLOG.md and VALIDATION.md. Create a new revision directory, define tests before geometry, keep parameter changes visible, and preserve rejected candidates. Commit source and exact generated evidence when available. A review report should name the commit, actual results and open questions. No supplier uploads, orders, paid services, or licensing changes without separate approval.
