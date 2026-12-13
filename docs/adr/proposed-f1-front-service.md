# Proposed ADR · F1 front service and the square floor

**Proposed for comparison · 13 December 2026**

F1 / W1 / H1 / D1 only. The pinned design remains the engineering control.

## Why the seam matters

The seam across the roof marks where the fixed roof ends and the removable front begins. Take off the fascia and the first thing a fingertip meets should be a ribbed pad projecting from the caddy. A person facing the middle of a stack should be able to pull that caddy straight toward them, even with the roof and both sides blocked.

The [earlier front-service study][front] placed a concealed release below the caddy. The [later floor decision][floor] retained rear loading. This proposal revisits extraction and the choice of square plate together.

| Feature | Pinned control | Proposed comparison |
|---|---|---|
| Plan view | Square roof ending at F0. Floor projects beyond it. | Square floor. Roof shares its width and rear edge, stopping short at F0. |
| Fascia | Three-piece lozenge with independently serviceable center cassette and endcaps. | Keep the three-piece reference. Compare a [one-piece front with the same attachment](proposed-f1-fascia-interface.md). In both cases the full front, including the return over the grip, clears the caddy path for service. |
| Caddy | Load and withdraw independently from the rear. | Withdraw through the front. Check rear loading and front reinsertion separately before choosing a return path. |

At the same plate width, moving the square to the floor costs usable roof depth. Measure the space needed for fingers, captive joints, wiring and the donor before choosing the setback. Keep the 40 mm nominal pitch. No plan dimension is frozen.

The [long floor experiment](../../engineering/long-floor/README.md) lets caddy depth vary independently of runner spacing. Keep the square floor as a control. A longer floor can use the guide up to the sloping front and tuck its ribbed grip into a low pocket in the fascia. Check the installed front against the grip, the tallest forward components and their wiring. For a middle bay, test access over the ribs with the lower fascia still installed.

## One deliberate pull

Start with an inert, supported assembly. Any future service requires power off and cables disconnected. Release the fascia from the front. Try carrying the instrument rails forward with it, keeping each carrier locked and both end stops in place. Preserve the simpler option of changing just the passive center cassette.

Pull the pad. Test whether the first small motion can clear a replaceable catch before a solid shoulder takes the withdrawal force. The guides steer the tray. A click and a raised marker in a recessed window should confirm actual capture. A blocked catch must leave the marker down. Compare with a fixed grip and separate thumb release.

For optional help from behind, reinforce both ends of the caddy's I/O plate close to the runners. A push there can start the released tray without pressing on connectors. Front withdrawal must work without that push.

## Keep the stack seated

Preserve [direct side bearing][bearing]. Give **each structural side plate** a closed-ended pocket on its top edge and a matching lug underneath. Chamfer the entry and leave clearance at the tip so the broad flats meet first. Try a little extra width in the second pocket to tolerate printed spacing error. Check restraint in both horizontal directions. The ribbon resists separation. Keep the fascia, skins and caddy clear of the compression path.

## Evidence needed for a decision

The [S01-F01 study][form] sampled cassette travel. [S02-A][coupon] sampled a single guide edge moving rearward and a separate registration coupon. Neither demonstrates this service sequence.

1. Compare both plans with the same measured payload. Sweep the entire tray, including rear plate and connector projections, through the narrowest opening. Reject a trapped flange, cable or rail.
2. Block access above and on both sides. Record grip clearance, release effort, one-sided binding and any movement of neighboring shells. Repeat with bare and decorated sides.
3. Check land contact and lug engagement across tolerance extremes. Try absent, worn and partially engaged catches. Reject false confirmation or unintended withdrawal.

No new CAD, fit, load or service tests accompany this proposal. Review the trade between reachable service and lost depth before revising the baseline.

[front]: https://github.com/sylin-org/artisan-cartridge-system/blob/48c563a9c4f855c2029a17d9ff384e2adf9c1088/docs/adr/0003-sequential-service.md
[floor]: https://github.com/sylin-org/artisan-cartridge-system/blob/48c563a9c4f855c2029a17d9ff384e2adf9c1088/docs/adr/0027-asymmetric-structural-floor.md
[bearing]: https://github.com/sylin-org/artisan-cartridge-system/blob/48c563a9c4f855c2029a17d9ff384e2adf9c1088/docs/adr/0019-structural-bearing-and-stack-registration.md
[form]: https://github.com/sylin-org/artisan-cartridge-system/blob/48c563a9c4f855c2029a17d9ff384e2adf9c1088/engineering/s01-f01/README.md
[coupon]: https://github.com/sylin-org/artisan-cartridge-system/blob/48c563a9c4f855c2029a17d9ff384e2adf9c1088/engineering/s02-first-contact/README.md
