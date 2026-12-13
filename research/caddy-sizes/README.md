# How much room should an F1 caddy offer?

**Sizing study 01 · 13 December 2026 · ACS-060 · proposal for measurement**

Try **one F1/D1 runner interface with a clear 180 × 180 mm payload area**. Keep a 185 × 185 mm outline on the same drawing until we have measured the Wyse. Put the datum at the rear connector plane. A small computer and a large one should both put their ports through a fitted backplate, even if their front edges end up in very different places.

[Download the offline Caddy Lab](https://github.com/sylin-org/artisan-cartridge/raw/refs/heads/main/research/caddy-sizes/Caddy-Lab.html) · [46 records with sources](donors.csv) · [Calculation script](study.py) · [Measure a donor](../../docs/design/DONOR.md)

![Four rear-aligned layouts on 180 mm squares. A Pi 5 and Radxa X4 leave 58 mm across. A GEEKOM A6 and Pi leave 8.25 mm. Three small boards run over by 4 mm and two NUCs by 33.2 mm.](rear-layouts.svg)

*Plan view, rear at the top. Each grid step is 10 mm. Dashed outlines include a trial 2 mm outside inset and a 6 mm gap between neighbors. The colored rectangles represent published dimensions. Plugs, wiring and airflow still need room.*

## Which dimensions deserve to be common?

The shell needs a repeatable runner profile and spacing, a seated stop, a catch and indicator position, an accessible pull pad, and a defined path for the rear plate through the front. Keep the two reinforced rear push areas near the runners. Everything between those edges can follow the hardware. A low, open cradle and a solid tray should be able to use the same guides.

Inside that boundary, start with **two useful layout templates**. A 60 × 90 rectangle beside a 120 × 120 square occupies exactly 180 mm across. Both are pencil lines on a drawing. Leave out permanent dividers, insert frames and universal mounting grids. A larger board can use the entire span.

| Clear rectangle, mm | Records within it | Why try it |
|---|---:|---|
| 60 × 90 | 4 of 31 | [Pi 5][pi5], [Radxa X4][x4], [X5][x5] and [Milk-V Mars][mars] all publish 85 × 56. They cover Arm, x86 and RISC-V. |
| 120 × 120 | 18 of 31 | [GEEKOM A6][a6] and [A8][a8] at 105.75 × 102.9, [Air12 2026][air12] at 109.1 × 107.63, [BRIX GB-BRU5][bru5] at 105 × 114.49, plus the [NUC 14 Pro][nuc14]. |
| 135 × 135 | 21 of 31 | A useful check on the next size up. It adds the [120 mm BKHD network board][bkhd], [A9 Max][a9] at 127.6 × 127.2 and [GT13 Max AI][gt13] at 127.6 × 126.1. These can use a wider portion of the same tray. |
| 180 × 180 | 31 of 31 | Includes the [146 × 102 Sigma][sigma], [140 × 147 Mini-STX][stx], [160 × 116 CM3588 NAS carrier][nas] and [170 × 170 Thin Mini-ITX][thin]. |
| 185 × 185 | 31 of 31 | Buys 5 mm for cabling or a wider row. Adds no single board in this sample. |

Counts are cumulative. Each record is considered **alone**, in either 90° orientation, with 2 mm around each edge. A 120 mm board needs at least 124 mm under that rule. Increasing the inset to 3 mm drops the 60 × 90 count to zero and the 120 mm count to 17. The full 180 mm square still holds all 31 rectangles with 5 mm on each side, exactly so for Mini-ITX. These insets are study variables. Process allowances, connector clearance and cooling have separate budgets.

There is a better reason to pair the Pi and X4 than their outlines. The [Pi drawing][pi5] and [X4 drawing, section 4][x4] both show **58 × 49 mm hole centers**. Lay one transparent mounting template over both. Check corner offsets, hole diameters, parts underneath, cooler access and port direction before sharing a single post. Even if only the jig is reusable, we have learned something useful.

## Two machines can do different jobs

**The useful cutoff is 114 mm.** With a 56 mm companion, a 6 mm gap and 2 mm on each outer edge, the other machine can occupy at most 180 − 56 − 6 − 4 = 114 mm along the rear. Measure that edge first. The processor is a poor guide. The [Radxa X4][x4] and [BRIX GB-BNIP-N100][bnipbox] both use an Intel N100, yet one board measures 85 × 56 and the other 154 × 110.

A GEEKOM host could run the workload while a small, independently powered Pi reports health to the fascia and stays available through a host reboot. Try a paper TWIN with the Pi at either end. The power and display leads on its long edge may face open space in one position and the host in the other. The arithmetic is identical.

| Row along the rear plate | Required width × depth, mm | Width left in 180 mm |
|---|---:|---:|
| Pi 5 + X4, 56 mm edges across | 122 × 89 | 58 mm |
| Pi 5 + X4, 85 mm edges across | 180 × 60 | 0 mm |
| A6 + Pi 5, 105.75 + 56 across | 171.75 × 106.9 | 8.25 mm |
| Air12 + Pi 5 | 175.1 × 111.63 | 4.9 mm |
| A9 Max + Pi 5 | 193.6 × 131.2 | 13.6 mm over |
| Pi 5 + X4 + X5, 56 mm edges across | 184 × 89 | 4 mm over |
| Two NUC 14 Pro assemblies | 213.2 × 111.5 | 33.2 mm over |
| Two [MeLE Quieter 4C][mele] **complete cases**, 81 mm edges across | 172 × 135 | 8 mm |

For these rows, add 2 mm at each outside edge **once** and 6 mm between neighboring outlines. Width is the sum of the widths plus the gaps and outer insets. Depth is the deepest item plus both insets. Each orientation is a trial. Port edges may force a different one. Three 56 mm boards would consume exactly 180 mm with 4 mm gaps. Try changing the gap in [Caddy Lab](Caddy-Lab.html) before spending the extra 5 mm on structure.

The two MeLEs are a useful check on our instincts. At 18.3 mm high each, a pair of intact fanless machines deserves a test in a ventilated cradle. First map where each case sheds heat and where every lead exits.

## Height can veto the whole layout

The [archived S01-F01 control][control] uses a nominal 40 mm pitch. Its floor top is at Z4 and its roof underside at Z36. That leaves **32 mm between plates** and only **25 mm above the placeholder payload base** at Z11. The 192 × 210 × 2 tray and 182 × 184 × 20 proxy were silhouette placeholders. The 208 mm between the sides includes space needed by the guides.

- [ASUS NUC 14 Pro, Table 1][nuc14box] gives a nominal 104.1 × 101.6. [Figures 17 and 18][nuc14] show 101.6 across, 107.5 front to back over the connectors and 29.53 from thermal module to M.2 peg. The mounting rows span 95 and 94.75 mm. A nominal four-inch square cannot locate those posts. Even with the full shell gap, just **2.47 mm** remains for everything above and below.
- [ASRock 4X4-8840U][as4] lists 104 × 102 × 36. [MINISFORUM BD895i SE][bd895] lists a 37 mm cooler before its fan. Both exceed the control's raw gap.
- The [LattePanda IOTA][iota] is roughly 19 mm thick including components. Its maker also calls for at least 13 mm of space below the board for cooling. Locate both dimensions from the same datum before combining them.
- Of the 15 case records, only the [MeLE][mele] and [BRIX GB-BNIP-N100][bnipbox] measure at most 32 mm thick. Only the MeLE is at most 25 mm. [Dell's slim Wyse 5070][wyse] measures 184 × 184 × 35.6 in the comparison orientation. Dell specifies vertical use. The board and cooler inside our donors remain unmeasured.

Compare a flat bed with a **single-piece cradle supported at its edges**. Can an underside cooler sit lower between the runners while preserving the front pull, floor clearance, backplate support and airflow? A 29.53 mm assembly needs 4.53 mm back just to reach the earlier 25 mm limit. Reject any proposal that relies on the cooler touching a shell plate or losing its intake.

## Design discoveries and next bets

1. **Measure one Wyse first.** Use the [worksheet](../../docs/design/DONOR.md) for one exact revision. Record the loaded outline, highest and lowest points relative to the board, mount pattern and the rear mating plane. Trace the connected plugs separately from the unplugged sweep. This is the missing measurement most likely to change the plan.
2. **Lay both squares on the same carrier.** Centering 180 on the earlier 192 mm tray leaves 6 mm per side. At 185 it leaves 3.5 mm. Check what remains for runner engagement, a replaceable catch and both push shoulders. Keep 180 unless measured hardware or access justifies the wider space. If neither works, revisit the layout before changing the interface.
3. **Test the new front.** With a hypothetical 220 mm square floor, 18 mm front setback and 2 mm rear plate, only 200 mm remains between F0 and the plate. The original 210 mm tray would extend beyond that interval. In the [front-service proposal](../../docs/adr/proposed-f1-front-service.md), reserve the grip deliberately. Block both sides and the top. A disconnected inert assembly must withdraw through the front with its backplate and must re-seat with positive capture. No cable or neighboring cartridge should have to carry the pull.
4. **Try two genuinely different payloads.** Use a Pi/X4 tracing to test a shared post template and a switch or NAS carrier to test whether a wholly different backplate can use the same runners. Preserve the archived rear-loading control. Keep height multipliers for a later study.

## Evidence and reproduction

[donors.csv](donors.csv) contains 31 board, carrier and assembly records plus 15 complete case records. Each row has its own manufacturer source and a note on what was measured. The sample deliberately includes close relatives, large controls and a few older devices. Counts describe this sample only. A case dimension cannot supply a missing PCB measurement. For example, [GMKtec G5S][g5s] is 72 × 72 × 44.5 externally. The [CWWK Elite F1 and F2][cwwk1] illustrate how two different enclosures can surround the same platform.

X and Y follow the listed plan dimensions or the stated drawing orientation. Z is the reported thickness or height, left blank where unknown. A 1.6 mm PCB thickness says nothing about loaded height. Component overhangs may be absent from a board outline. A compute module needs a carrier, so the [Mu example][mu] uses the 110 × 94 carrier. All results are necessary geometric checks. Mechanical interchangeability, thermal performance and physical service remain untested.

Open the downloaded HTML file locally. No network is needed for calculation. From this directory, run `python study.py` to check the embedded records against the CSV and print both tables. After editing a record, run `python study.py --sync` to refresh the HTML, then review the tables and illustration. The script uses the Python standard library. The expected counts identify this revision of the sample.

[control]: https://github.com/sylin-org/artisan-cartridge-system/blob/48c563a9c4f855c2029a17d9ff384e2adf9c1088/engineering/s01-f01/build.py#L13-L66
[pi5]: https://datasheets.raspberrypi.com/rpi5/raspberry-pi-5-mechanical-drawing.pdf
[x4]: https://dl2.radxa.com/x/x4/radxa_x4_product_brief_Revision_1.1.pdf#page=7
[x5]: https://docs.radxa.com/en/x/x5
[mars]: https://milkv.io/docs/mars/overview
[a6]: https://www.geekompc.com/geekom-a6-mini-pc/
[a8]: https://help.geekompc.com/hc/en-us/articles/18178531381391-GEEKOM-A8-Mini-PC-Specifications-and-SKU-Comparison
[air12]: https://help.geekompc.com/hc/en-us/articles/18181455107215-GEEKOM-Air12-2026-Edition-Mini-PC-Specifications-and-SKU-Comparison
[bru5]: https://www.gigabyte.com/us/Mini-PcBarebone/GB-BRU5-225H/sp
[nuc14]: https://dlcdnets.asus.com/pub/ASUS/NUC/TPS/NUC14_Pro_ProPlus_TPS_1.4_20250113.pdf?model=NUC14RVBU5#page=43
[bkhd]: https://bkminipc.com/download/bkhd-1264np-12-4l-data-sheet/?tmstv=1775214519
[a9]: https://help.geekompc.com/hc/en-us/articles/18179602072207-GEEKOM-A9-Max-Mini-PC-Specifications-and-Comparison
[gt13]: https://help.geekompc.com/hc/en-us/articles/18225483660175-GEEKOM-GT13-Max-AI-Mini-PC-Product-Specifications
[sigma]: https://www.dfrobot.com/product-2720.html
[stx]: https://www.asrock.com/mb/AMD/X600M-STX%20R2.0/index.asp
[nas]: https://wiki.friendlyelec.com/wiki/index.php/CM3588_NAS_Kit
[thin]: https://www.asus.com/us/motherboards-components/motherboards/business/pro-h810t-csm/techspec/
[mele]: https://store.mele.cn/products/mele-quieter-4c-fanless-mini-computer?variant=45240992301234
[nuc14box]: https://dlcdnets.asus.com/pub/ASUS/NUC/TPS/NUC14_Pro_ProPlus_TPS_1.4_20250113.pdf?model=NUC14RVBU5#page=15
[as4]: https://www.asrockind.com/en-gb/4X4-8840U
[bd895]: https://store.minisforum.com/products/minisforum-bd895i-se-motherboard
[iota]: https://docs.lattepanda.com/content/iota_edition/migration_guide_v1_to_iota/
[bnipbox]: https://www.gigabyte.com/us/Mini-PcBarebone/GB-BNIP-N100-rev-10/sp
[wyse]: https://www.delltechnologies.com/asset/en-us/products/thin-clients/technical-support/Wyse_5070_executive_summary_and_data_sheet.pdf#page=5
[g5s]: https://www.gmktec.com/products/gmktec-g5s-mini-pc-intel-celeron-n5095
[cwwk1]: https://cwwk.com/products/cwwk-firewall-mini-pc-core-i3-n305-n100-4-x-2-5-gbe-i226v-lan-fanless-router-computer-ddr5-8-gb-ram-256-gb-nvme-ssd-micro-firewall-appliance-support-windows-opnsense-tf-card-slot
[mu]: https://www.dfrobot.com/product-3155.html
