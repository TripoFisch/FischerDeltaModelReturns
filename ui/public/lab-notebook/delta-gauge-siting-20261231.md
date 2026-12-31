# Do the Middle River and Victoria Canal gauges sample the water their channels represent?

[Sturgeon lab notebook](https://tripofisch.com/sturgeon/lab-notebook/delta-gauge-siting-20261231.html) · Forecast verification · 2026-12-31 · completed

Both assignments held. Middle River lies in a shared opening near a fork. Victoria Canal’s conductivity probe is on the left bank. Surveyed ridges may separate moving water in parts of the canals.

## Question

Could bends, junctions, the intake position or a channel assignment explain a mismatch between a point reading and a reach average?

## Method

We checked all 23 conductivity locations in the paired Delta comparison. We compared the two targets with 21 other sites, including Grant Line and Bacon Island. We traced the archived positions and verified the channel identifiers in both available model inventories.

We projected public gauge and intake locations onto the declared channels. We measured turns and distance to a junction. The follow-up tests used DWR terrain, mapped water and seven 2022 USDA aerial views. We retained the failed terrain test and both alternatives.

We used the first 24 full UTC hours after publication of the 04:45 UTC Sturgeon 2.1.6 cycle. A separate check of named exports used only the earlier 01:15 cycle. Neither comparison uses subsequent gauge readings.

## Measured

Channel identity, length, bends, branch distance, relative gauge and intake location, surveyed water sections, modeled water volume and differences in predicted conductivity between nearby channels.

## Results

Middle River stayed on channel 144 and Victoria Canal on 229. Only Middle River was in the quarter closest to a modeled fork. The two do not share a strong bend signal.

The Victoria Canal conductivity location documented by DWR lies 172 m from the marker on the same channel. The Middle River marker lies just outside mapped water. The Reclamation and USGS station positions both lie inside. The records do not establish that a sensor moved.

Two drawn paths share a single submerged opening at eight of eleven Middle River sections. The median modeled volume was 1.029 times a survey estimate for the pair and 1.002 times for the seven surrounding channels. A test for excess storage failed.

The permit location of the CCWD Victoria Canal intake is 884 m from the export node. The earlier forecast put 1.40 to 1.564 cubic metres per second of export at that node across the 24 sampled hours. The map alone cannot establish where to remove the water in the solver.

A first divider test confused low land behind levees with a second channel. Requiring continuous mapped water on both sides cut 13 of 23 apparent dividers to one at Bacon Island. In the finer survey the model water level exceeded candidate ridges in 134 of 432 section-hours at Railroad Cut, 149 of 288 at Victoria Canal and none of 528 at Grant Line.

## Physics

A divided canal may carry different salt levels along its two banks. At a junction the drawn paths can share water even when the map shows separate lines. Volume checks should include neighboring channels.

## Prediction

The two closest Middle River channels differed by a median 0.36 µS/cm in the 04:45 forecast. Victoria Canal and its nearest alternative differed by 1.82 µS/cm. No observed errors were scored.

## Decision

Keep both assignments and the current salt split. Test reversible exchange between the two sides of a canal while preserving total water and salt. Seek independent bank and depth observations before changing the forecast.

## Limitations

The paired starts preserve array positions. Earlier channel identities rely on the available inventory order. The operator and instrument may use different reference points. We could not confirm the submerged sensor depths.

Terrain and forecast levels do not measure overtopping. A shift of 25 cm substantially changed the counts. Branch allocation matters for the survey volume and some fine-grid sections have incomplete outer coverage.

These are repeated samples within a single issued forecast for the physical comparison. Victoria Canal also helps set starting conductivity. This is not an independent test of forecast accuracy.

## Reproduction

Run audit.py with the frozen 01:15 and 04:45 UTC snapshots and three DWR grids as described in README.md. The six regression checks use the saved study outputs.

## Record history

- 2026-12-31 · 10:39 UTC · Registered the siting audit. SHA-256 004c9aecf7ef6eed9153bca989b855e8465d2ffdf3fcd4ec181036f43c0f633b.
- 2026-12-31 · 10:48 UTC · Added an exploratory survey diagnostic after visual review. SHA-256 6c88155bcb57faa1b413170d5bb00bf10b205eda97b97856127a21f25c5a68a1.
- 2026-12-31 · 10:54 UTC · Registered a separate export check on the earlier 01:15 UTC issue. SHA-256 b2ab216abed5ac7b79a376b0352dba329d3f016ea4c6ae70f22cdde315c5a944.
- 2026-12-31 · 10:56 UTC · Registered a volume check after finding overlapping lines. SHA-256 5665499c63415f858752d14a708e1e35fbf0721b6b50427d7f0973711c237a93.
- 2026-12-31 · 10:58 UTC · Registered a sensitivity check at the forecast levels after visual review. SHA-256 1f6738e4faa0b99d533e523fb8b68a026d74e7d9f58e0d5004cf63e94e7f8feb.
- 2026-12-31 · 10:59 UTC · Registered two alternatives after the first method confused low land with water. SHA-256 b44ee406fa4218b73b35a0d98818a43add337694ec9ef5ca315279af43cd7b31.
- 2026-12-31 · 11:03 UTC · Closed as a diagnostic. The shared bend and excess-volume explanations failed. No forecast or map edit.

[Evidence and original files](https://tripofisch.com/sturgeon/lab-notebook/delta-gauge-siting-20261231.html#evidence) · [Record](https://tripofisch.com/sturgeon/lab-notebook/records/delta-gauge-siting-20261231.json)
