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

## Physical screening (not production qualification)

Start with inert PETG and appropriate material comparison coupons. Record printer, slicer/version, exact STL hash, filament and lot, dryness, orientation, nozzle, layer, extrusion, chamber/bed settings, measured temperature if available, conditioning, part dimensions, cooled bow/twist, insertion force, play and binding. Test independently produced mating parts and repeated prints; maintain safe fixtures. Use 220 mm witnesses before printing full plates. Provisional 0.3 mm bow over 220 mm is a screening hypothesis, not a release spec. ASA/ABS need suitable ventilation/exhaust. No live electronics or loaded stacks in these tests.

Any structural load, fatigue, creep, thermal, electrical, flame/EMI or safety assertion must have a suitable test and stated conditions. No load ratings from intersection volume or unvalidated FEA. Keep OEM cooling and power initially; no hot swap, exposed mains or unqualified stacking.

## Revision deliverables

Each new engineering/<revision>/ should contain a README (purpose, baseline, parameters, conclusions, limitations), dependency/environment record, executable parametric source, tests and raw logs/results, STEP/STL and assembly exports, CAD-derived renders, and a file/hash manifest. For large artifacts use verified archives with reconstruction instructions; a source-only substitute is not equivalent. Archive failures. Put policy decisions in ADRs, keep normative specs describing the current design, and update ROADMAP.md and backlog status. Record actual commit and push/PR state; never claim a test or upload that did not occur.
