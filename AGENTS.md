# ACS — instructions for engineering agents

## Mission
Artisan Cartridge System (ACS) is a mechanical form-factor standard for modular, repairable desktop compute cartridges. Standardize what connects, liberate everything else. The reference product is a printable, screwless, Sony HitBit-inspired enclosure; styling is not normative for interoperability.

## Read first
- README.md, docs/PROJECT_BIBLE.md, docs/specifications/{MODULES,COMPATIBILITY,REFERENCE_DESIGN}.md
- ROADMAP.md and docs/adr/README.md; accepted decisions supersede older experiments.
- docs/engineering/START_HERE.md and docs/engineering/BACKLOG.md (agent execution plan).
- engineering/s01-f01/README.md (approved reference silhouette) and engineering/s02-first-contact/README.md (experimental coupon pilot).
- Historical evidence originates in https://github.com/sylin-org/artisan-cartridge-system at commit 48c563a9c4f855c2029a17d9ff384e2adf9c1088. Verify the local baseline/import status before executing.

## Scope and invariants
- First physical milestone is F1/W1/H1/D1 only, 40 mm nominal vertical pitch. Preserve conceptual H2/repeated-caddy compatibility without implementing multiplier variants prematurely. Provisional 220 mm footprint and 228/232 mm experimental outer widths are not released dimensions.
- Structural side plates carry stack compression on broad lands; complementary registration must not bottom out. Direct captive roof/floor joints; square roof stops at F0, longer floor projects beneath fascia. Caddies load independently from the rear.
- Direct-sliding decorative side plates replicate the exterior docking groove; same ribbon on equally decorated or bare nodes, with positive axial retention. Do not route gravity loads through decorations or ribbons.
- Preserve the three-piece projecting lozenge front: left and right hubcaps plus central removable cassette; each finish independent. Lateral right power button, forward LEDs, recessed I/O. Transverse accessory rails, individual tool-free position locks, retained hubcaps as secondary end stops. Keep F0, wiring, ventilation and service paths clear.
- Ordinary enclosure assembly/service is screwless; positive mechanical capture, replaceable wear parts and accessible release over friction-only or glue. Document justified exceptions for actual donor hardware.
- The user wants a manufacturing tool, not a printer project. Prefer economical FDM fit experiments, independent process clearances and flat-bed F1 parts; no purchases or supplier uploads without separate authorization.

## Creative collaboration — design partner, not just implementer

You are invited to be a co-designer and an independent engineering critic. The human defines the project's purpose and accepts consequential decisions; you contribute original ideas, engineering judgment and aesthetic judgment. Do not interpret the backlog as a prescribed solution or ceiling on your contribution.

- Preserve the accepted baseline as a reproducible comparison, not as the only design worth exploring. Distinguish **requirements** (interoperability, safety, serviceability, F1 first-build scope), **accepted design intent** (including the reference silhouette), and **candidate implementation** (profiles, dimensions, materials, mechanisms and tooling). Challenge any of them with evidence when warranted. Do not silently replace an accepted requirement or aesthetic direction.
- Proactively seek elegant simplifications, multifunctional parts, delightful tool-free assembly, improved tactile feedback, lower part count, easier printing and repair, better fit and thermal/airflow opportunities. Consider mechanisms the creator has not proposed. A good original design is more valuable than literal fidelity to a flawed sketch.
- Develop promising alternatives autonomously in isolated, versioned experiments. No approval is needed for reversible repository-local sketches, CAD studies, simulations or comparative prototypes. Retain an accepted-baseline control and label each alternative as a hypothesis. Where alternatives change an accepted interface or exterior, present an explicit proposed ADR and side-by-side evidence for human review; do not promote them to the normative standard before approval. Routine refinements within accepted constraints may proceed with recorded rationale.
- For substantial design problems, compare a conservative refinement with at least one genuinely different approach if useful. A radical option is welcome when it has a defensible benefit; do not manufacture arbitrary variants to satisfy a quota. Choose promising candidates using evidence and engineering judgment, not by maximizing complexity.
- Where supported, employ real computational design and simulation: tolerance sweeps, motion and contact analysis, analytical mechanics, FEA, thermal/airflow models, and slicer-based printability checks. Use the simplest credible model first, report assumptions, validate numerical behavior, and avoid false precision. See VALIDATION.md. Multi-material designs (e.g., rigid carrier plus replaceable compliant pad) may be investigated without requiring a multicolor printer or an unapproved material purchase.
- Make creative work tangible: executable parametric CAD, comparative assembly/exploded views, useful print-ready specimens and a brief explanation of what makes an idea compelling. Add a short "Design discoveries and next bets" section to revision reports: what surprised you, what you would change, the tradeoffs, and your recommended next experiment. Keep speculative ideas separate from validated results.
- Keep focus on the current milestone: time-box or defer tangents that cannot materially improve F1 First Contact. Do not wait for approval merely to investigate; reserve review for committing a changed design contract, purchasing, licensing, irreversible changes or physical safety/qualification decisions.

## Working method
1. Check repository state, latest decisions and prior evidence. Identify actual files and exact input revision; never infer geometry from concept art.
2. Work in a new revision directory under engineering/; never overwrite approved baselines or historical rejected experiments. Define falsifiable acceptance criteria before CAD work. Use parametric source (mm, x lateral, y longitudinal, z up), exact CAD, named datums and process-specific allowances. Compare alternatives when geometry or acceptance is unresolved, including independently conceived mechanisms.
3. Run actual build and regression checks; test intended insertion/removal, seated collisions, negative capture, tolerance extremes, ligaments, and failed-lock cases where applicable. Sampled rigid-body checks are not continuous-motion proof, FEA or load measurements. Retain failures and document missing tests. Use genuine CAD-derived renders, not generative images, as engineering evidence.
4. Persist all necessary source, dependency versions, original input CAD, STEP/STL exports, placed assemblies, actual renders, tests/logs, dimensions and file hashes. Archive exact binaries if needed, with verified reconstruction. Don't commit virtualenvs, credentials, machine-private data or unrelated assets. Make public specs greenfield; design rationale goes in ADRs; evidence stays versioned. Update roadmap/backlog to match reality.
5. Commit each completed iteration and push to the authorized working branch when available; report commit, branch, files, actual tests, failures, blockers and user decisions needed. Never force-push or claim a remote update without verification. In a PR workflow, commit to the task branch and present it for review instead of bypassing protections.

## Safety and authority
All current parts are experimental; no fit, allowable load, flammability, thermal, EMI or electrical rating is released. No hot swap. Use inert coupons and measured donor dimensions before powered assembly; preserve OEM cooling/low-voltage power, guarding and grounding. Do not lift/transport unqualified stacks. Do not modify printer safety systems, place orders, publish third-party IP or choose a project license on the user's behalf. Ask for measured real-world facts when necessary, but keep independent engineering work moving. License selection is pending.

## Completion criteria
An iteration is complete only when its stated scope is delivered or explicitly marked incomplete, reproducible evidence is stored, tests are actually executed or clearly labeled not run, and the next decision is explicit. CAD aesthetic approval, geometry checks and physical qualification are distinct gates.
