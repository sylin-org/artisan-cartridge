# F1 design review 01 · What should come away in your hands?

[Illustrated critique and trial sheet](F1-review.pdf) · [Brief for a fresh reviewer](F1-brief.pdf) · [Current exterior](../../../../engineering/ribbon-01/README.md)

**Proposal under review.** Two AI reviewers using the same model examined ACS separately, one from industrial design and one from service and human factors. They had no project conversation, no access to one another’s feedback and no account of what the team favored. These are design hypotheses. No human participant handled a prototype and no interface decision changed.

For a new review, share just **page 1 of the brief**. Collect an answer before revealing pages 2 and 3. Save this page and the critique until the reviewer has committed to an opinion.

## Before the explanation

The industrial design reviewer saw the stack and the side detail. The service reviewer saw only the stack. Both knew they were looking at an early proposal. These are excerpts from their first replies.

> My first read is a compact, retro-futuristic electronic unit with removable modules, somewhere between a game console and a piece of industrial computing equipment.
>
> The yellow ribbed rectangle is where my thumb wants to go first. I’d press it to release something, then try pulling the recessed middle section forward.

*Industrial design*

> I’d steady the left side with my left hand and put my right thumb on the small yellow ribbed patch.
>
> The triangles look like alignment marks, and I can’t tell which way to move the strips or whether they’re already locked.

*Service and human factors*

Both saw grip texture at the back of the long strips. Neither could confidently identify the scale or say what the I and II bars meant. One entertained play/pause controls. Neither first response described three structural shells with one shared sliding floor in the middle. The two front panels and two red bands leave room for several different counts.

## After the explanation

Each reviewer then received the intended sequence, approximate dimensions, printing route, earlier [tray motion](../../../../engineering/live-01/README.md), [rear layout](../../../../engineering/twin-01/README.md) and an optional inverted upper rail section. The industrial design reviewer also saw [concept illustrations](../../family/README.md) of Graphite, TWIN, LINK and ORBIT. The old front sliders were explicitly identified as superseded. The PDF brief distills this material for reuse.

### The strongest reason to build ACS

> The strongest idea is that the structure stays on the desk while the electronics come out.

*Industrial design*

Both reviewers picked middle-bay service as the demonstration worth building. A person should be able to shut down and disconnect the target, support its electronics through removal and leave neighboring machines and their cables alone. Test this against a wall with a second column beside the first. If the entire stack has to move for routine service, or stacked cooling proves impractical, reconsider the value of the architecture.

### The strongest argument about the fascia

> I’m also suddenly holding a loose part with both hands. What does that separation buy me?

*Industrial design*

> The face creates a useful pause before the electronics move.

*Service and human factors*

| Question | Separate face, current proposal | Face attached to the floor, challenger |
|---|---|---|
| What happens on release? | The shell gives up its front. The newly exposed grip invites a second action. | The shell releases the front. The next pull moves the whole cartridge. |
| Where is the benefit? | A chance to check cables and read a shared-tray warning. Tray loads stay off the trim. | Both hands stay on the assembly. Controls and a display can travel with their board. |
| What needs solving? | Parking the front, managing any harness and holding the tray in place independently. | A real load path behind the grips, protection from premature movement and bench access to change the face. |

The industrial design reviewer proposed bringing the pads about 8 mm around each front corner, adding finger purchase and small opposing chevrons. A cream line could show which catch has moved. Treat any such line as evidence of the part driving it. A moving hook cannot by itself prove the floor is seated. Start with a paper overlay to see whether the extra marks help or crowd the corners.

### The TWIN trap

The service reviewer proposed a deliberately impossible request. **Replace B while keeping A available.** Both computers share a floor and rear plate. Pulling one out also moves the other. Recognizing the conflict before disconnecting either machine counts as success.

The industrial design reviewer preferred A/B to I/II. Preserve the one- and two-rib tactile cues, repeat the letters at both ends, include power inside each rear port outline and leave space for names. The order reverses in rear view. Make the shared disconnect visible before release. Offer TWIN to owners who maintain a pair together. For independent maintenance, one board per case already solves the problem.

### Can one case justify the conversion?

In a separate follow-up about single-color printing, the industrial design reviewer preferred spending on the fit of the front, a consistent shadow line and tactile pads over applied graphics. The diagonal corner can carry the family identity alone. Follow it into the empty side groove. The second case then fills that line with a contrasting ribbon.

A donor enclosure may take less space and already solve cooling and port access. A first build should improve something immediately. Candidates include bringing two loose boards into one appliance or putting network lights in sight while leads face the wall. Compare against the donor on the same desk before selling expansion as the benefit.

### What about the ribbons?

The two tips read as alignment marks. The service reviewer would put a direction cue at the rear grip, away from the two fascia catches. The industrial design reviewer would compare a front-entry strip tucked into the diagonal shoulder if users need to rearrange cases often. Test rearrangement separately from routine tray service. The current strips stay in place during that service.

Both reviewers wanted printed evidence before choosing the reversed section. The 4.30 mm minimum in the brief combines a reversed taper with a 0.70 mm shallower cut. The original minimum is 3.40 mm. At original depth, reversing the taper in the section study gives 3.64 mm. Compare full-length samples from two services for insertion effort, play, wear, wrong-way entry and failure location. Check whether a person can distinguish a bind from a seated click. The alignment marks cannot prove capture of both shoes or holding force.

## Design discoveries and next bets

**Facilitator’s recommendation.** Keep both fascia paths open. Use one inert weighted floor and a removable link behind the face to test both behaviors with the same grip and exterior. The link is a mockup device. A working connection would require separate load and retention checks.

1. Establish a baseline with the present [side pads](../../../../engineering/pad-01/README.md). Record the first touch and whether both hands find the pads. Try the wraparound mockup separately.
2. Hold grip shape constant for the fascia comparison. Start each new participant on one variant, alternate which comes first and record the first attempt separately from the crossover. Keep the simulated cable bundle and desk clearances identical.
3. Give the impossible TWIN task, then permit both boards to come out. Use inert dummy connections only. Record prompts, cable tension, tray support, where the face goes, ribbon touches and movement of the stack. Stop at any unintended release, loss of support or pull on a tether.
4. Ask for reconfiguration only after service. Measure rear room and whether leads have to move. Compare the two approaches to ribbon entry only if rearrangement proves troublesome.

Prefer the path that avoids disturbance and handling errors before comparing speed. If people understand the shared outage and still reject TWIN, change the configuration. More labels will not solve that objection.

[Reference revision bf3ce9b](https://github.com/sylin-org/artisan-cartridge/tree/bf3ce9bdcbd1309455830dd49b4b836f3b9860df) · [Ribbon detent proposal](../../../adr/proposed-f1-ribbon-detent.md) · [Front service proposal](../../../adr/proposed-f1-front-service.md)
