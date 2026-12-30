# Does the actual flood solver reproduce the laboratory comparison?

[Sturgeon lab notebook](https://tripofisch.com/sturgeon/lab-notebook/delta-flood-native-20261230.html) · Bay-Delta water pathways · 2026-12-30 · completed

The actual Rust water solver reproduces the earlier flood-front comparison. A separate conservative scheme reached the measurement points closer to the observed times but overstated some obstacle peaks.

## Question

How closely do the native water and sediment-carrying face flows reproduce the earlier one-dimensional reduction on a dry bed and two obstacles?

## Method

Run both Rust schemes directly at a sequence of grid sizes. Check against published video readings, conservation of water and a passive dye, a still-water test and the earlier independent reductions.

## Measured

Compare 765 unobscured laboratory observations, 900 including the obstacle, arrival timing and sampled peaks. Repeat with an orthogonal orientation, a wider strip and a smaller time step.

## Results

The 48 runs of the original native solver matched the earlier reduction within 0.0045 mm of mean depth error. Counts of wrong wet labels and mean arrival errors agreed.

Across the three beds, the native semi-implicit solver had mean depth error 18.64 mm and sampled arrival error 0.594 s. The earlier conservative alternative gave 15.54 mm and 0.123 s.

At the two obstacles the alternative increased mean peak errors from 20.66 to 23.98 mm and from 25.34 to 26.32 mm. Changing the orientation or strip width changed sampled depths by less than 0.001 mm.

## Physics

The stand-alone test used the actual two-dimensional code on strips of constant width. Water and a synthetic dye, carried using the reported face transfers, balanced to roundoff. A small mismatch remained between requested and delivered outlet discharge.

## Prediction

The numerical approximation reproduces the laboratory ranking. The evidence concerns depth and timing over seconds in a controlled flume.

## Decision

Retain the comparison harness and keep the existing momentum schemes. Investigate the prescribed transfer at shallow openings separately.

## Limitations

The flume measurements are sampled water levels in three clear-water releases. The synthetic tests check numerical accounting. Neither measures a change in field forecast accuracy or the effect on New Hope.

The dye check uses a separate donor calculation. Cross-channel variation, vegetation and real levee geometry were absent.

## Reproduction

Run the comparison guide from the repository root. The checks read committed evidence without native dependencies. Replaying both versions requires the pinned laboratory inputs and historical Rust source.

## Record history

- 2026-12-30 · Registered before evaluation.
- 2026-12-30 · Retain the comparison harness and keep the existing momentum schemes. Investigate the prescribed transfer at shallow openings separately.

[Evidence and original files](https://tripofisch.com/sturgeon/lab-notebook/delta-flood-native-20261230.html#evidence) · [Record](https://tripofisch.com/sturgeon/lab-notebook/records/delta-flood-native-20261230.json)
