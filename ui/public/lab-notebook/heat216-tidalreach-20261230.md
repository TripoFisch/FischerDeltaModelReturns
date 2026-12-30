# Can the rolling thermal estimate predict an omitted Old River gauge and both Mallard branches?

[Sturgeon lab notebook](https://tripofisch.com/sturgeon/lab-notebook/heat216-tidalreach-20261230.html) · Bay-Delta water temperature · 2026-12-30 · completed

At Old River near Bacon Island, the rolling estimate reduced error to 0.503°C. The two marsh branches gave different answers.

## Question

Does the frozen trailing heat estimate help at additional thermometers it has never used?

## Method

Old River at Bacon Island has support throughout the seven historical launches, and two Rush Ranch branches have three later windows each. They test river, slough and marsh water with very different exchange. Two channels at the Delta Cross Channel have only one start. No new site is eligible to become a donor here.

## Measured

Compare temperatures on matching UTC quarters across seven 2026 issue dates. The original six sites contribute 50,345 readings, the ten other sites 18,031. Five more sensors are reported separately with 12,884 readings. Water and forecast weather agree through 334 hours on six starts and 332 hours on the last.

## Results

Registered before comparing these estimates.

The Bacon Island thermometer gave 0.503°C root mean square error against 0.846°C for the simulated channel, 0.856°C for holding, 0.568°C for the damped estimate and 0.507°C for daily weighting. The rolling rule beat water and holding together on six of seven starts.

The rolling estimate reached 0.804°C at First Mallard and 0.853°C at Second Mallard. Channel errors were 0.799°C and 1.011°C. The two single-start locations gave 0.660°C and 0.809°C.

All earlier channel-temperature checks and 68,376 matched readings were retained. Maximum relative thermal ledger error stayed below four parts in a billion.

## Physics

Bacon Island supports the hypothesis that a local measured cycle and the recent heat exchange carry information missed by channel means. Each marsh branch has its own water exchange and the comparison cannot isolate that mechanism.

## Prediction

One fully represented new site cannot establish reliable gains over daily weighting. The short marsh histories include a loss against unadjusted water.

## Decision

Retain the rolling method for further offline tests. Keep new sites out of its donor set.

## Limitations

No established timely water receipts, instrumental uncertainty guarantees or timing-matched competitor forecast. Keep every protected period closed.

The later positions are map projections rather than surveyed sensor depths. Some sites have only one or three usable launches. Hourly observations never receive extra weight by interpolation. These are retrospective estimates of sensor temperatures.

## Reproduction

Run python -IB tools/validation/heat216_tidal_20261230/audit_tidalreach.py from the repository root to recheck the paired evidence. The reconstruction guide lists the earlier archive dependencies and replay commands.

## Record history

- 2026-12-30 · Registered the study before evaluating its new estimates at 2026-12-30T17:41:31.484260+00:00.
- 2026-12-30 · Retain the rolling method for further offline tests. Keep new sites out of its donor set. Recorded at 2026-12-30T17:58:06.422634+00:00.

[Evidence and original files](https://tripofisch.com/sturgeon/lab-notebook/heat216-tidalreach-20261230.html#evidence) · [Record](https://tripofisch.com/sturgeon/lab-notebook/records/heat216-tidalreach-20261230.json)
