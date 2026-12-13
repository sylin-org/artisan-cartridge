# ACS validation and evidence protocol

## Geometry and mechanical intent

Before building, declare candidate dimensions, datums, units, exact source and test oracle. Name each test and record pass/fail/skipped/error with numerical inputs, expected outcome and measured result. Keep earlier failing geometries and results as regression cases.

For every relevant candidate, check:

- CAD validity, intended solid count, finite positive volume, STEP reimport and STL mesh integrity; use explicit numerical tolerances.
- Nominal seating, intended axial movement and release, sampled translations and rotations; check contact vs positive-volume overlap. Record sample spacing and kernel tolerance. A blocked single pose does not prove no continuous escape path.
- Minimum root ligament and clearance throughout the geometry, registration land contact and boss-tip clearance, relevant tolerance extremes, direct/decorated ribbon capture, and failed/absent locks. Positive capture is not strength.
- Fit envelope and independent extraction; no interference with protected caddy/electronics, wire or airflow regions. Measured hardware is required for donor fit.
- F1 print envelope including brim, orientation and support; assess expected warpage, not just small-feature accuracy.

Use CAD-derived assembled/exploded/orthographic and close-up views of real exported geometry. Mark any concept illustration separately. Report geometric, mechanical, aesthetic and physical status independently. Negative results belong in the record.

## Computational design and simulation

Creative exploration is encouraged. A simulation is engineering evidence only for the modeled conditions; not a physical result or a safety certification. Select the simplest adequate method and document why it is appropriate.

- Rigid-body motion/contact: define reference frames, constraints, friction assumptions if modeled, sample density or continuous solver method, collision tolerance and failure modes. Include adversarial escape paths; distinguish geometric blocking from load capacity.
- Analytical mechanics or FEA: state material model, print orientation/anisotropy assumptions, elastic properties and provenance, boundary conditions, loads/contact, mesh and solver versions, convergence or sensitivity checks, benchmark/sanity comparisons and limitations. Report estimated deflection/stress and uncertainty, not an allowable load or qualified life. If material data are unavailable use clearly labeled sensitivity ranges, not fabricated properties. Avoid linear-elastic claims outside their regime.
- Thermal/flow: state power and boundary conditions, fan/duct assumptions and heat-transfer limitations. Do not claim actual donor temperatures without measurement.
- Tolerance/optimization: declare variables, constraints, sample distributions and rationale, objective functions and stopping criteria; preserve failed cases and random seeds. Compare alternatives against the same baseline and test oracle; do not optimize away necessary service or safety clearances.
- Printability: run an available slicer on actual exported geometry when useful; preserve printer/profile/version, orientation, support, time/material estimates, build-volume checks and warnings. If a solver/slicer is unavailable, report the missing capability and use defensible geometry/analytical checks where appropriate. No invented outputs.

For substantial alternatives, publish an evidence-backed comparison (including aesthetic/serviceability tradeoffs) and CAD-derived views. Record which requirements are unchanged, which design decisions are challenged, and which require human approval. Mark baseline vs experimental candidate and proposed vs accepted ADR explicitly.

## Physical screening (not production qualification)

Start with inert PETG and appropriate material comparison coupons. Record printer, slicer/version, exact STL hash, filament and lot, dryness, orientation, nozzle, layer, extrusion, chamber/bed settings, measured temperature if available, conditioning, part dimensions, cooled bow/twist, insertion force, play and binding. Test independently produced mating parts and repeated prints; maintain safe fixtures. Use 220 mm witnesses before printing full plates. Provisional 0.3 mm bow over 220 mm is a screening hypothesis, not a release spec. ASA/ABS need suitable ventilation/exhaust. No live electronics or loaded stacks in these tests.

Any structural load, fatigue, creep, thermal, electrical, flame/EMI or safety assertion must have a suitable test and stated conditions. No load ratings from intersection volume or unvalidated FEA. Keep OEM cooling and power initially; no hot swap, exposed mains or unqualified stacking.

## Revision deliverables

Each new engineering/<revision>/ should contain a README (purpose, baseline, parameters, conclusions, limitations), dependency/environment record, executable parametric source, tests and raw logs/results, STEP/STL and assembly exports, CAD-derived renders, and a file/hash manifest. For large artifacts use verified archives with reconstruction instructions; a source-only substitute is not equivalent. Archive failures. Put policy decisions in ADRs, keep normative specs describing the current design, and update ROADMAP.md and backlog status. Record actual commit and push/PR state; never claim a test or upload that did not occur.
