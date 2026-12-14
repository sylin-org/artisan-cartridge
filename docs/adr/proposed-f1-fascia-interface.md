# Proposed ADR · One attachment for two kinds of fascia

**Design proposal · F1 · 13 December 2026**

[Project](../../README.md) · [Design notebook](../design/family/README.md) · [Front service](proposed-f1-front-service.md)

A maker should be able to print a simple one-piece nose today and fit a display with two pluggable lozenge caps next year. The shell should accept both with exactly the same gesture.

Let the face project farther forward for electronics while holding the diagonal seam, shell and caddy in place. The [depth study](../../engineering/deep-front/README.md) proposes a 36 mm projection for the next display fixture. Separate the cable route from the connector access space. A terminated lead may need an open channel and a disconnect behind an end cap. Check the installed front, first release and complete removal with real hardware before fixing the depth.

Carry a short chamfer across the bottom of the entire removable front. In the [lower chamfer study](../../engineering/return-01/README.md), holding the foremost point fixed and lifting it 8 mm brings the inclined face forward without extending the enclosure. The underside turns back toward the shell. Preserve this distinction between the fascia and the single straight slope on the bare wall.

[![ORBIT 03 showing a render in progress on a narrow display between the Graphite endcaps](../design/previews/orbit.webp)](../design/family/orbit.png)

*ORBIT · A display module behind the inclined face. Both images are concept illustrations. No panel, dimensions or clip geometry have been selected.*

## What the shell sees

Give both fronts the same locating faces, hook positions, positive clips, seated stops and front-accessible release. Keep the same approach, clearance and removal path. A useful first artifact would be a short gauge that reproduces the shell's mating surfaces. Two makers could check their fronts against it before either prints a complete enclosure.

| | One-piece fascia | Modular fascia |
|---|---|---|
| Shell attachment | Build the mating features into the back of the nose. | Put the same features on a rigid, removable bridge. |
| Face | Shape the center and lozenge ends as one body. | Plug a center cassette and two separately retained endcaps into the bridge. |
| Routine change | Exchange the whole nose. | Change a passive center or individual cap when accessible. |
| Caddy access | Release the nose and expose the pad. | Release the assembled bridge and expose the same pad. |

A manufacturer could use the same replaceable latch pieces on both. The shell never needs a special adapter for the screen. Keep the fascia clear of the load-bearing sides. Nobody should have to press on glass to seat the assembly.

## What the owner can change

[![An open graphite bridge above a separate left lozenge cap, dark display cassette and red power endcap](../design/previews/bridge.webp)](../design/family/bridge.png)

*One candidate bridge with the three pieces in front of it. The amber parts suggest replaceable catches. Wiring and electronics are omitted.*

A cap is a place to put a function. Keep a familiar power key on the right through several changes of screen. Exchange a plain left cap for a tactile page key. A passive cap still closes its end of the accessory track. Pluggable describes the mechanical joint. Electrical connections are optional and require separate review.

Give each joint one job. The bridge clips secure the entire fascia to the shell. A separate latch secures each cap to the bridge. Each instrument locks in its own position on the transverse track, with the endcaps as secondary stops. Releasing a cap must leave the bridge attached and the screen secure. A witness for the bridge can only report bridge capture. It cannot certify both caps or the caddy.

## A screen for each computer

The inspiration is a small ultrawide panel integrated into the sloping cassette. Leave the external monitor housing, stand and cable bulk outside the concept. Start with one glanceable question per machine. Which node is rendering, and how far along is it? A NAS might instead show the drive being rebuilt. Keep a dark mode and distinguish missing data from zero activity.

For TWIN, compare one continuous panel divided into persistent A and B regions with two independent narrow modules. A shared panel needs a controller to collect both states. Disconnect B in a mockup. A should keep updating and B should read *unknown*. Keep the physical A and B identifiers legible with the display off. The computer's controls and mechanical lock indicators must still work without a display.

## How it comes apart

With power off and external cables disconnected, pull the complete fascia forward to a supported service stop. Allow room to unplug any internal lead by its housing. A short, strain-relieved service loop must stay out of the latch path. The stop supports the display while the owner disconnects it. Then release the front completely and pull the exposed ribbed caddy pad. Side-loaded instruments can be changed on the bench even when neighboring cartridges block both ends in use.

## First comparison · ACS-040

Use a blank one-piece front, a bridge with inert caps and a weighted dummy display. Keep the same shell fixture for all three.

1. **Exchange.** Fit each front twice in alternating order. Record flushness, play, release force and any change in gesture. Reject a shell modification, shim or extra fastener.
2. **False clicks.** Block one shell catch, half-seat a cap, then remove a cap entirely. Check the individual witnesses and carrier retention in each state. Failure of a cap must never free the fascia.
3. **Real package.** Measure the panel's dead border, controller board, connector, flex bend and cable route. Check the viewing angle from a seat and through the tilt of the fascia. Leave room for the grip, side lugs and intended airflow. Compare the fit with a passive blank.
4. **Middle of the stack.** Block the top and both sides. Prove the stop supports the front, the plug is reachable and the entire bridge clears the caddy withdrawal path. Reject a cable that takes the weight or a release that depends on side access.

This extends the original [three-piece front](https://github.com/sylin-org/artisan-cartridge-system/blob/48c563a9c4f855c2029a17d9ff384e2adf9c1088/docs/adr/0028-three-piece-lozenge-front.md), [instrument rails](https://github.com/sylin-org/artisan-cartridge-system/blob/48c563a9c4f855c2029a17d9ff384e2adf9c1088/docs/adr/0031-modular-fascia-accessory-rails.md) and [end stops](https://github.com/sylin-org/artisan-cartridge-system/blob/48c563a9c4f855c2029a17d9ff384e2adf9c1088/docs/adr/0032-fascia-endcap-rail-stops.md). The bridge and service stop are candidates. Fit, force, endurance, wiring and thermal performance remain untested.
