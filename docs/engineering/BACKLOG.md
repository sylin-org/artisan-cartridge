# Active execution backlog

Status: planning, not validated hardware. User has narrowed the first fabrication effort to F1/W1/H1/D1. Do not interpret this as deletion of the broader interface standard.

| ID | Priority | Work | Exit condition |
|---|---|---|---|
| ACS-010 | P0 | S02-B corner profile, entry and tolerance | A2 vs radius/lead-in variants, 50 and 220 mm witnesses, valid exports, positive capture probes and documented escape-search limits |
| ACS-020 | P0 | Reconcile section width, bearing and registration | Explicit 220/228/232 mm datum comparison, minimum ligament study, non-bottoming lands, no unapproved dimensional freeze |
| ACS-030 | P0 | Positive axial retention and release | Ribbon + decorative direct slide + roof/floor/caddy locks; test locked/unlocked, both mating planes, accidental pull and intended service |
| ACS-040 | P1 | Functional fascia fixture | Rail positioning lock, captured end stops, independent cap release, actual 3010 and USB hardware envelope assumptions marked, no wiring interference |
| ACS-050 | P1 | Printer-independent print/test pack | Slicer-oriented parts and gauges, process-specific allowances, print orientation, full-length witness, repeat-fit worksheet and estimated material |
| ACS-060 | P1 | Wyse 5070 donor measurement | Measured board, mounting, cooler, connectors and cable envelope; report fit or fail with assumptions removed |
| ACS-070 | P1 | Integrated inert F1 shell (S03) | All four plates, rear closure/caddy, three-piece front, overlays; assembled, exploded and extraction CAD scenes; validated nominal geometry only |
| ACS-080 | P2 | Physical First Contact | User supplies printer or approves RFQ; measure coupons, flatness and repeated fits; record process and failures |
| ACS-090 | P2 | Inert mechanical qualification | User-approved loads, controlled fixtures, creep/fatigue and service tests; no rated claims until evidence supports them |
| ACS-100 | Later | Powered F1 reference and ecosystem | Actual cooling, guarding, grounding, temperature and independent service qualified; then consider multiplier variants and release |

## Current workbench

The creator prefers [Ribbon 01](../../engineering/ribbon-01/README.md) for the F1 side treatment. Keep the paired marks and small LOCK beside the tip. Remove the separate release and use a pull-through detent. For ACS-030 and ACS-050, try the 32 mm sample tail against the 35 mm track. Measure seating, accidental rearward withdrawal, wear and sensitivity to print orientation. The [proposal](../adr/proposed-f1-ribbon-detent.md) leaves the positive axial retention criterion open. The push-release versions below remain controls.

For ACS-030 and ACS-040, [Grille 01](../../engineering/grille-01/README.md) integrates the two chevrons into the sliding catch. Test grip on its flush face, return, capture and reading the marks with one shoe disengaged. The front gauge cleared all 31 wraparound slots. The upper lip obstructed the straight vertical probes over TWIN and the tray grip also crossed six. Check rib stiffness and print orientation, then compare flow resistance with a real harness, filter and neighboring bay. [Exterior proposal](../adr/proposed-f1-wrap-grille.md).

For ACS-040 the [short pad comparison](../../engineering/pad-01/README.md) favors the 19 mm five-rib pad and a small mouth bevel. Before choosing it, check the thin rear rim, assembly of the covered stem, spring return, comfort and side access. The separate tray catch remains open.

The [pressure cap and ribbon experiment](../../engineering/line-01/README.md) separates front retention from the caddy and proposes a flush track. ACS-030 now has a positive axial obstruction in a sampled rigid model. Next test the tooth keeper, spring, tolerance stack, one-shoe false engagement and a jammed key. For ACS-040 compare front access to a side pressure tab between horizontal neighbors. For ACS-070 restore independent caddy retention and short-seat indication. [Decision still open](../adr/proposed-f1-side-index.md).

The [TWIN service model](../../engineering/live-01/README.md) integrates two wall bolts, caddy pins, moving shutters and blind guide ends in a 40 mm middle bay. ACS-030 and ACS-070 remain open. The current checks cover one-sided retention, empty and short seating, guide float and sampled motion. For the [paired catches proposal](../adr/proposed-f1-paired-catches.md), compare a corner coupon with and without its replaceable detent. Measure end position, oblique flag visibility, slider drift and the effort to release each side. Test a skewed tray and a jammed side. Keep the independent cap catches, ribbon end locks, board retention and structural qualification separate.

The [lower chamfer study](../../engineering/return-01/README.md) recovers display space inside the existing footprint. For ACS-040, compare the bevel as a finger contact for fascia removal with the separate ribbed pad for caddy withdrawal. Test in a middle bay with both neighbors in place.

For ACS-040 the [deeper fascia study](../../engineering/deep-front/README.md) finds room for a display and transverse cable behind the face. The 8 mm side passage blocks the 10 mm plug gauge. Try a front-accessible disconnect and test pulling to a supported stop with the actual harness.

The [long floor study](../../engineering/long-floor/README.md) compares 202 and 216 mm decks on the same guides. For ACS-040, preserve a space under the display for the grip. A deep display clipped the upper corner of the long payload in the 40 mm bay. Check the actual component heights, cable route, lip clearance and grip access before choosing a caddy length.

[TWIN 01](../../engineering/twin-01/README.md) carries one documented board pattern twice on the accepted floor shape. Both pitches passed the sampled extraction checks with the I/O plate aboard. For ACS-060, the Wyse 5070 still needs a [measured profile](../../engineering/twin-01/wyse-5070.md) before cutting holes. For TWIN, check the cable turn with a real disconnected lead, rear socket retention and assembly onto the bosses before designing the front controls.

The [sloping front study](../../engineering/delta-front/README.md) adds a forward stop for each ribbon and tests clearance with simple fascia end gauges at both heights. ACS-030 still needs rear retention and release. For ACS-040, try a full-width removable front with both end caps and check finger access to the seated floor in a stack.

The [first development build](../../engineering/workbench/README.md) exercises ACS-020 and ACS-030 on the [monobloc and sliding-floor proposal](../adr/proposed-monobloc.md). Two pitches, a single-piece shell, a pair of removable ribbons and a sliding floor now have reproducible CAD and a visual review. Positive axial catches, the foundation, two-sided stiffness under load, the fascia and the complete donor service sequence remain open. The kit of separate panels remains a design choice for comparison.

Next, test whether a bottomless shell can accept its floor with a neighboring cartridge missing, then with one above and below. Include an off-center pull and the release motion. Measure the change in runner spacing at both ends. Record the free span, unsupported travel and cable path needed by the proposed folding console.

## First iteration boundaries

Begin with ACS-010 and ACS-020. Use the [reference index](START_HERE.md#reference-material) when comparing the original joints. If feasible, prototype one reversible axial lock under ACS-030. Record which specific interface each result covers. Keep S01 as the visual control and leave printer selection open. A 256 mm or larger nominal bed is the current screening target. Check the usable area for each machine and profile.

## Design exploration lane (continuous, within each milestone)

[Genesis](../design/GENESIS.md) records the right-hand section, last-rib grip and click-and-bump witness. [One shell, many lives](../design/family/README.md) adds the front grip, paired pockets, LINK, TWIN, rear cable organizer, cooling alternatives and a possible networked UPS. Concept art establishes no qualification.

| Relevant work | Comparison worth keeping |
|---|---|
| ACS-020 / 030 | Check both locating pockets with skins and ribbons free to move. A disabled or half-engaged catch must leave the marker down. |
| ACS-040 | Cross-fit [one-piece and modular fascias](../adr/proposed-f1-fascia-interface.md) on the same fixture. Use a dummy ultrawide panel to check independent cap retention, cable access and supported removal. |
| ACS-040 / 070 | Compare [front withdrawal](../adr/proposed-f1-front-service.md) with rear service. Block access above and to either side. Check the full rear plate, grip, instrument carriers, plugs and wiring. |
| ACS-060 | The [sizing study](../../research/caddy-sizes/README.md) compares 180 and 185 mm clear plans. Use the [donor worksheet](../design/DONOR.md) for the Wyse before selecting either. A simple switch makes a useful second test of how much of the shell can stay common. |
| ACS-100 and beyond | Compare rear intake and floor exhaust with front intake. Evaluate network shutdown in simulation before considering shared utilities. |

This is a parallel lane for creative contributions, not a new gate that delays every task. Agents may investigate unexpected mechanisms, alternative joinery profiles, compliant inserts, assembly rituals, component consolidation, manufacturing efficiency, and original industrial-design details. Prefer one or two well-motivated experiments over a large catalog of untested concepts. A new candidate may outperform the accepted baseline; preserve the baseline, compare using the same test oracle and report the recommendation. Changes to accepted architecture, external interface dimensions or approved reference appearance require human acceptance of a proposed ADR before promotion. Reversible local exploration does not require prior approval.

## User decisions and dependencies

- Real donor measurements, printer acquisition/approved outsourced lot and any cost commitment.
- Final overall footprint, supported load classes and qualification criteria.
- Hardware and software license selection; public visibility is not licensing.
- Visual changes to the reference exterior, if required by mechanical engineering.

Autonomous work may continue on comparison studies, inert coupons, regression tooling and docs while these remain open. Never fabricate physical results or assume authorization for purchases.
