# Give one device a home

Copy this page into a design note for a specific model and board revision. A good first contribution can be a set of measurements, a traced connector outline, or a clear explanation of why the board does **not** fit. Leave unknowns open. Remove serial numbers, network addresses and credentials from photographs.

[See LINK and TWIN](family/README.md) · [Front-service proposal](../adr/proposed-f1-front-service.md) · [Validation protocol](../engineering/VALIDATION.md)

The [TWIN example](../../engineering/twin-01/README.md) shows how one board drawing places the mounts and the matching backplate openings together. The [Wyse survey](../../engineering/twin-01/wyse-5070.md) shows what remains to be measured when only a service manual is available.

## Identify the donor

| Field | Record |
|---|---|
| Device, model, hardware revision | |
| Board markings, version and optional daughterboards | |
| Function to preserve and controls the owner needs | |
| Proposed face, depth, number of boards and number of caddies | |
| Evidence available and limits of the claim | |
| Date, instruments and measurement uncertainty | |

Start with supplied documentation and safe, disconnected hardware. Preserve the original enclosure and cooling as references. Leave hazardous power and battery assemblies intact. Work with an inert surrogate for clearance checks.

## Map it in millimeters

Mark the front and rear in every drawing. Choose a repeatable origin on the board, show the positive directions of the three axes and use the same origin for every feature. Use X across the case, Y along its depth and Z up. Mark each entry measured, documented, estimated or unknown.

| Feature | Position, extent and clearance | Source or uncertainty |
|---|---|---|
| Board outline, underside and tallest assembly | | |
| Mounts, support surfaces, donor fasteners and keep-outs | | |
| Rear ports, plugged cable bodies and bend space | | |
| Power input, original insulation, shields and ground contacts | | |
| Air inlet, outlet, heat sources, fan and cooler | | |
| Switches and indicators, orientation and viewing path | | |
| Caddy, full backplate travel and grip space | | |

## Follow one signal

Pick a port or control. Map its **front legend → physical component → rear connection**. Repeat for each channel. For LINK, track port numbers around the back. For TWIN, check the letters with color hidden. Document whether a light guide, extension or new electronics would be needed.

## Review the fit

- Record what stays with the shell, what moves with the caddy and what must be unplugged first.
- Check the smallest opening along the entire path, including mounting heads, strain relief and the rear plate.
- Mark any donor-specific screws. Explain why each is needed and whether ordinary shell service can remain tool-free.
- Trace the cooling path alone and surrounded by neighbors. Identify anything the original case provided that the new one must replace.
- Show a failure as carefully as a success. Give its location, the evidence and the smallest change worth testing next.

**Current result** — Unknown / blocked / measured / modeled / tested. Describe exactly which claim the evidence supports. A match for one revision says nothing about a silent board change under the same retail name.
