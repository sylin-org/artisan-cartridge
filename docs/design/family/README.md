# One shell, many lives

**ACS design notebook 01 · 13 December 2026**

[Project](../../../README.md) · [Genesis](../GENESIS.md) · [Original gallery](../genesis/README.md) · [Front-service proposal](../../adr/proposed-f1-front-service.md) · [Industrial design review](../reviews/01/README.md)

What should survive when the computer inside changes? Start with the machine you can feel under your hand. The seam tells you what opens. The grip tells you where to pull. A worn catch has a part number. A different maker can give the next board a home in the same shell.

[Listen to the two fascia catches](../sound/Fascia.wav). A light brush as the centre settles between the caps, a crisp click on the left, then a fuller one on the right. This [synthesized stereo sketch](../sound/clicks.py) imagines one left-to-right press. Try the reverse order on an inert prototype. Does the fuller sound follow whichever side seats last? Each side should only click and raise its own marker when its catch engages. The separate bridge latch still has its own job.

These are design intentions and experiments for review. The nine illustrations are AI-generated concept art. Click a picture for its original PNG. The [checksum list](SHA256SUMS) identifies the originals. Use the [engineering records](../../engineering/START_HERE.md) for geometry and evidence.

## The smallest useful standard

Think in three separate terms.

| Term | Question | Example |
|---|---|---|
| Form factor | How much space does it occupy? | F1 is one unit wide and high. D1 is our first depth. |
| Cartridge | What do I install, handle and service? | One shell and its fitted parts, including a sliding caddy. |
| Capability | What can I do with it? | Two computers can share one cartridge. Backup power can serve several. |

Keep F1 as the smallest enclosure in the first family. Smaller boards buy us room for a second board, a duct or a hand. Try two boards on one caddy before inventing a smaller grid. Two independently removable trays, larger footprints, repeated caddy levels and a carrier for complete miniature computers are separate future investigations.

The same distinction helps with identity. The silhouette tells you where a cartridge belongs. The fascia tells you what it does. A changing light can tell you what it is doing **now**. Those three things change at different rates.

## 01 / Graphite, with the front in view

[![The short roof meets the full-width removable front just behind the vermilion sleeve. A pocket is visible in the right structural edge.](../previews/graphite.webp)](graphite.png)

[First seam study](fascia.png) · [Seam and side pocket](graphite.png)

Follow the line across the top. Everything ahead of it belongs visually to the nose. The proposal starts with a **square floor and a shorter roof** aligned at the back. The fascia fills the missing depth and wraps down over the caddy's protruding ribbed grip. A double chamfer gives the nose its lozenge profile. The right endcap carries four forward lenses and a recessed side button. A front port sits back in shadow, with room for fingers around the plug.

There are three different reasons to open this end of the machine.

1. **Change the finish.** Exchange the passive center cassette while the instruments and their wiring stay put. Choose the finish of each cap separately.
2. **Change the instruments.** Try removing a bridge carrying the transverse tracks. Adjust each locked carrier on the bench. The retained endcaps are secondary stops. Check cable slack and the route past a neighbor.
3. **Change the hardware.** After shutdown and disconnection, clear the full front and pull the caddy by its pad. The rails guide. Aim for a soft, deliberate breakaway as a replaceable catch releases. A rear push on the two reinforced shoulders is optional. Neither a spring ejector nor access behind the stack should be needed to present the grip.

The [proposed decision record](../../adr/proposed-f1-front-service.md) compares this with the square-roof, rear-service control. We still need to prove the rear plate clears the entire shell and the fascia can leave without pulling on a wire. Keep the earlier [Last Rib](../genesis/04-the-last-rib.png) as a rear-grip alternative.

## 02 / A pair of pockets

[![The locating tab on the upper side plate is poised over a closed-ended pocket on the lower one.](../previews/registration.webp)](registration.png)

The image shows one side. Repeat the pairing on **both left and right structural plates**. Lower a cartridge until the shallow lugs find the pockets. The closed ends check fore-and-aft motion. The flanks check sideways motion. Leave space under each tip so the surrounding flats meet first. A positively retained joining ribbon resists separation. Decorative sides repeat the docking interface while keeping stack weight on the structural plates.

Check this little joint in the larger system. What supports the lowest machine on a desk? Can a distorted skin lift a corner before the ribbon takes up play? Could the rear fins or a bright cap accidentally become the highest bearing point? A pair of printed walls on adjustable spacers can answer more than a perfect isolated corner.

The same care belongs in the caddy. A clean click marks the moment of engagement. A protected bump driven by the catch lets a finger check it later, including with the power off. If both catches matter, a one-sided catch must never report full capture. Put wear into replaceable shoes, pawls **and their mating surfaces**. Try keeping a spare under the left cap, with its number molded into the recess.

## 03 / LINK

[![An unmanaged switch in the F1 family with eight small light windows and an uninterrupted red sleeve](../previews/link.webp)](link.png)

A perfectly ordinary unmanaged Ethernet switch is a particularly good test of the project. Its owner likes what it does. They want it to belong on the desk.

Design a caddy for the exact board revision. Reuse the board's mounting points, including donor screws where appropriate. Keep routine enclosure service tool-free. Cut the rear I/O field to suit the original ports. Try passive light guides between the existing LEDs and eight windows in the fascia. Check whether light from port 3 bleeds into 4. If the path bends too far or crosses the release, move the windows or let the original lamps show at the back.

The design succeeds even if the switch never knows ACS exists. The same invitation extends to a powered USB hub, a KVM, a DAC, a capture device or the router that has been doing its job quietly for years. [Record one donor](../DONOR.md) and give another owner a place to begin.

## 04 / TWIN

[![TWIN showing the ribbed ivory A and vermilion B controls and independent lights](../previews/twin.webp)](twin.png)

There is a familiar little pleasure in seeing **A** beside **B**. It recalls paired MSX cartridge slots and the A and B drives of early PCs. Here, behind each letter, there is a whole computer.

Give two Raspberry Pis separate controls and status indicators. Carry each letter and its color from the ribbed key to the caddy and the rear connector group. Keep the letters legible without color. A person looking behind the machine should be able to follow B even though left and right have reversed.

Try asking someone to restart B while A is busy. Can they identify the right key without hesitation? Does touching B disturb A? Independent control needs its own verification. With a shared tray, removing either board still means shutting down and disconnecting both.

## 05 / ORBIT

[![A flush ultrawide status screen with a pixel planet, job name and amber progress bar](../previews/orbit.webp)](orbit.png)

Give each machine a tiny ultrawide screen of its own. The dark panel follows the slope of the cassette and the red power cap still turns the corner. From across the desk you can see which machine is working. Up close you can read the job and its progress. On TWIN, imagine the left and right halves of the same glass belonging to A and B.

[![A single bridge, the two detached lozenge caps and the unlit display cassette](../previews/bridge.webp)](bridge.png)

The trick is behind the glass. Put the locating surfaces and clips on a rigid bridge. Let the two caps and the center plug into it independently. Give a one-piece fascia the same attachment geometry on its back. A person changing the whole front should feel the very same click with either version.

The [shared fascia proposal](../../adr/proposed-f1-fascia-interface.md) explores a supported pause to unplug the screen, a test for a missing endcap and a gauge a second maker could use to check fit.

### ECLIPSE · One continuous lens

| At rest | At work |
|---|---|
| [![Unlit smoked wraparound visor with a narrow vermilion lip](../previews/eclipse-dark.webp)](eclipse-dark.png) | [![Front load trace and temperature gauge on the right return](../previews/eclipse.webp)](eclipse.png) |

Try a one-piece smoked faceplate over three independently replaceable flat displays. Give the ultrawide the front and each small display a side return. Keep the bends dark to hide the edges. The tiny red key behind the lens is an alternate placement to test for reach and interference during removal.

An optional ESP32 could render read-only health data locally. Let an owner assign each panel a role. Repeat critical information on the front when a neighbor obscures a side. Test stale input, a dark mode, off-axis legibility, internal reflections and whether the panel outlines disappear when unlit. The pictured readings are illustrative. Keep the shared clips, grip access and supported disconnect in the comparison.

## 06 / Around the back

The **backplate** travels with the caddy and fits its board. A possible **rear fascia**, affectionately the *Backsia*, gives several different boards the same facilities at the rear. Try it first as a removable cable comb with numbered parking clips. Power down and disconnect both boards, park the A and B leads in order, change the shared caddy, and see whether every cable finds its way home.

A frame that stays on the shell needs an open passage for the whole moving assembly. Check plug bodies, strain relief, cable bends, latches and exhaust. A simple organizer earns its place on those merits alone. A shared power rail, docking connector or fan carrier would each need a separate design and qualification.

### Let the shadow line breathe

Compare the earlier [front intake proposal](https://github.com/sylin-org/artisan-cartridge-system/blob/48c563a9c4f855c2029a17d9ff384e2adf9c1088/docs/adr/0029-fascia-air-intake.md) with a rear intake. In the new sketch, air passes over the heat source, two fans push it down through the floor and a shallow channel between the structural sides directs it toward the shadow line beneath the fascia.

Could the roof below complete that duct? Test a self-contained duct alongside it. Account for a lone unit on a desk, the bottom of a stack, and a cartridge in the middle of a 3 × 3 array. Check the effect of removing a neighboring fascia, blocking a slot or stopping one fan. Watch for a shortcut around the heat sink, hot air reaching the next intake and noise at the narrow exit. Fan clearance at a 40 mm pitch is an open question. Preserve the donor's cooling while investigating.

## 07 / A personal rack for the agentic age

Picture eight thin clients around a ninth instrument cartridge. A task lands on one machine. Another reads a file. Two more take work. A small map shows you which one is busy and, when you walk round the back, which cable belongs to it. Let observable activity drive the display. Give stale data an *unknown* state and give every light an off setting. A passive cartridge belongs here just as much.

| Possible cartridge | What its face might tell you | What it could share |
|---|---|---|
| NAS | Which drive is active or needs attention | Storage for several machines |
| Gateway | Link state and traffic | Routing, DNS and VPN through a compatible appliance |
| UPS | Remaining runtime and whether the mains supply is present | Backup power and a low-battery signal |
| Instrument | The identity and condition of a neighbor | An optional, read-only view of the stack |
| Cooling | Fan status and measured temperature | An airflow path for a declared arrangement |

### One cable changes what the stack can do

A UPS with a supported data interface could connect by USB to a compatible gateway or small management host. [Network UPS Tools](https://networkupstools.org/docs/user-manual.chunked/Overview.html) could share its state over the local network. [OPNsense with os-nut](https://docs.opnsense.org/manual/how-tos/nut.html) and [OpenWrt with NUT](https://openwrt.org/packages/pkgdata/nut-server) are candidates to evaluate against actual hardware. An unmanaged LINK can pass the traffic. A host must still read the UPS. The data cable and the backup power connections have different jobs.

Try a simulated outage first. Stop taking new jobs, let workers save their state, then stop storage clients before the NAS. Keep the network path and coordinator powered until the last dependent machine has had time to respond. Test a lost message and an unreachable client. Use measured runtime margins and explicit deadlines. On recovery, bring up networking and storage before restarting work. This ordering is a proposed policy, separate from basic UPS monitoring. It must work even when every agent is offline.

## The next useful question

Place an inert F1 between neighbors. Block the top and both sides. Ask a new pair of hands to find the right control, tell whether the caddy is locked, park the cables and withdraw it. Watch where their fingers go first. That is where the next design revision begins.

[Engineering backlog](../../engineering/BACKLOG.md) · [How to evaluate a claim](../../engineering/VALIDATION.md) · [Return to ACS](../../../README.md)
