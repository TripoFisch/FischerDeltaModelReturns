# Can the floodway width stop growing when the banks are reached?

[Sturgeon lab notebook](https://tripofisch.com/sturgeon/lab-notebook/delta-flood-bounded-20261230.html) · Bay-Delta water pathways · 2026-12-30 · completed

A bounded monotone channel rating detected all seven broad cases without false spills. It reduced average error, but the higher-quality flood subset remained weaker on area and speed.

## Question

Can a monotone bounded section and an explicitly activated branch improve the geometry on a withheld water year while conserving discharge?

## Method

Withhold one entire October–September water year. Train only on remaining 2015–2023 measured rows. Compare current channel fitting in both ingest orders, checked parallel channels and bounded alternatives.

## Measured

Report water-year support, mean absolute and log errors, per-visit misses and false activations. Repeat without poor-quality readings and at matched channel offsets.

## Results

Holding out one water year, the original adapter order missed every flood and averaged 203.04 m width, 95.36 m² area and 0.155 m/s velocity error. Restored pairs with the current fitter gave 113.38 m, 66.04 m² and 0.069 m/s, with two false spills.

Pooling descending log measurements and bounding width reduced those errors to 41.47 m, 50.57 m² and 0.047 m/s. None of 65 classifications was wrong. The separate middle activation gave 40.61 m, 51.42 m² and 0.048 m/s.

On the three paired measurements rated Fair or Good, the pooled fit raised area error from 167 to 267 m² and velocity error from 0.242 to 0.368 m/s versus the restored current fit.

## Physics

Bounding width addresses a real extrapolation problem. The unresolved paired-flow area still matters for travel time.

## Prediction

Historical floodway diagnostic only. No operational or forecast score changed.

## Decision

Keep the bounded relationship as a candidate. No operational selection until reliable paired sections support the gains.

## Limitations

Only three flood pairs had matching offsets and three were rated Fair or Good. They were different subsets. The year labels include October–December 2023 under water year 2024.

Original ingestion order is specific to the recorded reply. These are development tests with known discharge.

## Reproduction

Follow README.md in tools/validation/delta_flood_onset_20261230. Fetch the channel and visit records, then run verify.py offline. The complete acquisition cache remains outside the repository. The numerical replay matched all nine result files.

## Record history

- 2026-12-30 · Registered after detecting archival order dependence and unrealistic high extrapolation in the combined fit. No water-year exclusions on this sample have yet been scored.
- 2026-12-30 · Completed the registered study and repeated the shared diagnostics offline. All 91 ambiguity, 650 geometry and 70 split checks passed. No operating assumptions changed.

[Evidence and original files](https://tripofisch.com/sturgeon/lab-notebook/delta-flood-bounded-20261230.html#evidence) · [Record](https://tripofisch.com/sturgeon/lab-notebook/records/delta-flood-bounded-20261230.json)
