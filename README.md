# Artisan Cartridge System

**Computing, assembled by you.**

Artisan Cartridge System (ACS) is a family of printable, repairable enclosures for the hardware you already own. Start with a single desktop computer. Add a switch, storage or a second machine. The cartridges themselves form the rack.

[![Graphite F1 concept. A vermilion sleeve wraps around a charcoal enclosure with a sloped three-piece front and a ribbed rear.](docs/design/previews/graphite.webp)](docs/design/family/graphite.png)

*Graphite · F1 concept illustration. The first mechanical interfaces are still experimental.*

[Explore the designs](docs/design/family/README.md) · [Browse the original six studies](docs/design/genesis/README.md) · [Start engineering](docs/engineering/START_HERE.md)

**Follow the grille around the corner.** [Compare three F1 fronts](engineering/grille-01/README.md) and [operate the stack](engineering/ribbon-01/Ribbon.html). The middle TWIN has a bank of slots above each board position. The front openings remain clear under the next cartridge.

[![Three front treatments and the continuous side ribbons on the F1 TWIN stack](engineering/ribbon-01/Ribbon.png)](engineering/ribbon-01/README.md)

**Watch the two arrows meet.** Slide the ribbon forward until the ivory tips line up beside LOCK. A spring tucked into the replaceable ribbon provides the proposed click. Pull straight back to release. [See the rear detent move with sound](engineering/ribbon-01/Click.mp4) or [inspect the CAD and short test pieces](engineering/ribbon-01/README.md).

[![Paired ivory tips and small LOCK lettering beside the engraved diagonals](engineering/ribbon-01/Detail.png)](engineering/ribbon-01/README.md)

**Service the middle cartridge.** [Operate an F1 TWIN](engineering/live-01/README.md) or [watch the 12-second cycle](engineering/live-01/Service.mp4). Release either catch first, remove the whole front and pull both boards out between two stationary neighbors. Try closing it with the caddy 4 mm short. Then try an empty bay and watch the two little windows.

[![CAD render of the TWIN caddy fully extended and the entire fascia carried to the left](engineering/live-01/Live.png)](engineering/live-01/README.md)

*This view comes from the dimensioned CAD assembly. The catches are a proposal under test. The gallery below shows concept illustrations.*

**Try the working CAD study.** [Review the sloping front](engineering/delta-front/README.md) or double-click `ACS.cmd` in a checkout. The red diagonal shows where each wall meets the removable fascia. Turn the shell, pull out the floor, slide back the joining ribbons and compare 40 mm with 50 mm. The offline review runs in a browser.

**Give that floor a job.** [Inspect the TWIN caddy](engineering/twin-01/README.md) with two Raspberry Pi 4B board outlines. Take the electronics away to see the mounting pattern, trace the two power paths from behind, then slide the whole assembly out through the front.

**Where does the grip go?** [Look inside the fascia](engineering/long-floor/README.md). Compare two deck lengths on the same rails, uncover the ribbed grip and see how a deeper display affects the space for a board.

**Follow the cable.** [Vary the fascia depth](engineering/deep-front/README.md) while the caddy stays put. Look from the side and above to see where the display, cable and plug fit.

**Turn the lower edge under.** [Compare three chamfers](engineering/return-01/README.md) and see how a change in the silhouette can free up room behind the screen at the same overall depth.

## Give the switch a good home

That little Ethernet switch under your desk already does its job beautifully. Imagine giving its board a fitted tray, a backplate that lines up with its ports, and eight small windows that carry its own lights to the front. Now it looks like it was born next to your computer.

**A complete ACS cartridge can contain zero ACS-specific electronics and run zero ACS-specific software.**

| LINK · Eight ports | TWIN · Two computers |
|:---|:---|
| [![LINK with two groups of four numbered activity lights](docs/design/previews/link.webp)](docs/design/family/link.png) | [![TWIN with ivory A and vermilion B keys, each with separate indicators](docs/design/previews/twin.webp)](docs/design/family/twin.png) |
| A simple switch. The cables face the wall. The lights face you. | Two Raspberry Pis share one tray. Each gets its own controls and indicators. |

Those A and B keys might remind you of the cartridge slots on an MSX, or drives A and B on an old PC. Here, each letter stands for a whole computer.

F1 describes the face of the cartridge. Its depth is a separate choice. What goes inside is up to its maker.

## A screen of its own

[![ORBIT 03, a Graphite cartridge with an ultrawide screen in its sloping fascia showing a render at 74%](docs/design/previews/orbit.webp)](docs/design/family/orbit.png)

*ORBIT · Which machine is rendering? How far has it got? You can tell from your chair.*

The screen sits between two pluggable lozenge endcaps. Keep the power button you like, change the display, or fit a simple one-piece nose. [See the fascia in pieces](docs/adr/proposed-f1-fascia-interface.md). Both versions should click into the same shell the same way.

## What makes it a cartridge?

The **shell** stays. Its two structural sides carry the stack. A **caddy** slides inside on guides and carries the hardware and its rear I/O plate. The **fascia** gives that hardware a face. On the modular version you can finish each of its three pieces independently.

In the [front-service proposal](docs/adr/proposed-f1-front-service.md), the seam across the top of Graphite marks the edge of the whole front assembly. With the machine powered down and disconnected, removing the front reveals a ribbed pad on the caddy. Pull it toward you. The design challenge is to make this just as easy in the middle of a stack.

| A joint you can feel | A spare you can find |
|:---|:---|
| [![A short locating lug above its matching pocket on the side wall](docs/design/previews/registration.webp)](docs/design/family/registration.png) | [![Three numbered spare parts nestled inside a vermilion endcap](docs/design/previews/06-for-the-second-owner.webp)](docs/design/genesis/06-for-the-second-owner.png) |
| Both side walls get locating pockets. The broad flats around them bear the weight. | Imagine opening an endcap years from now and finding the very part that wore out. |

We want a satisfying click when a catch engages, and a little raised marker you can check in the dark. The test is simple. Disable the catch, push the caddy all the way home, and the marker must stay down.

## A personal rack with personality

[![A study of three stacked cartridges in vermilion, graphite and ceramic, each with a different face](docs/design/previews/05-the-colony.webp)](docs/design/genesis/05-the-colony.png)

*The Colony · Three interpretations of the same silhouette.*

We love the optimism of old Sony HitBit computers. A floppy drive deserved a sweeping sleeve of its own. Even the vents turned the corner. We want to bring that delight to everyday hardware, right down to the way a printed rib meets your thumb.

The long-term goal is a shared mechanical interface. A completely different visual style should fit, too. [Genesis](docs/design/GENESIS.md) explains the joinery, the tactile details and the design of the first family.

## Where things stand

The first target is **F1 at D1**, one unit wide and high, on a nominal **40 mm vertical pitch**. The first donor candidate is the standard Dell Wyse 5070. First Contact starts with small, inert samples to test fit, capture and release. External dimensions, donor fit, cooling and loads remain unqualified. No hot swap or transport of unqualified stacks. License selection is pending.

- **Have a device in mind?** [Compare board sizes and try a TWIN layout](research/caddy-sizes/README.md), then record the dimensions of your particular board on the [donor worksheet](docs/design/DONOR.md).
- **Interested in the mechanics?** Compare the [front-service proposal](docs/adr/proposed-f1-front-service.md) with the [original engineering evidence](docs/engineering/START_HERE.md#reference-material).
- **Ready to experiment?** Read the [backlog](docs/engineering/BACKLOG.md), [first assignment](docs/engineering/CODEX_FIRST_TASK.md) and [validation protocol](docs/engineering/VALIDATION.md). Engineering agents should also read [AGENTS.md](AGENTS.md).

*Build the computer worth keeping when the computer inside it changes.*
