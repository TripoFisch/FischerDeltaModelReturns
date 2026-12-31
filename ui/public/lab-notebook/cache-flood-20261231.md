# Does a widening floodplain slow the crest enough to match Yolo?

[Sturgeon lab notebook](https://tripofisch.com/sturgeon/lab-notebook/cache-flood-20261231.html) · River routing · 2026-12-31 · completed

The measured channel shape improved the timing of the first rise but brought crests through too early. Slowing the water in the channel margins helped the peaks. None of five physical alternatives passed the full comparison.

## Question

Can channel shape and slow bank water carry a flood through the mapped reach without imposing a travel delay?

## Method

We integrated storage over the mapped reach with two measured sections, varying the total count between 16, 32 and 64 cells. Each cell carried water according to its measured area or one of four other relations. The hypotheses included travel at mean water velocity and two limits on how much moving water occupies the wider banks.

Four independent tests checked steady flow, dry cells, pulse order, conservation, future input exclusion and travel at known speed. A test with extremely small residual flows exposed rounding in the constant-velocity inversion. Direct multiplication for that linear case and a roundoff allowance in the derivative test resolved it before scoring.

## Measured

Flow RMSE and MAE in m³/s, discharge above and below the survey range, signed and absolute clock errors in hours, storm-level water error and numerical storage residual in m³, clipping, wins against each control and mesh sensitivity.

## Results

On 20 earlier storms, direct shape cut the first-rise error from 3.42 to 2.53 hours. Peak error rose from 1.60 to 3.85 hours. The 32-cell root mean squared errors in m³/s were 80.23 for direct shape, 83.61 for constant width, 142.10 for mean water velocity, 73.21 for slow margins and 77.69 for moving margins. The 13-hour shift scored 72.52 and the two-store comparator 70.48.

Slow margins reduced peak error to 2.30 hours, still higher than the two-store 1.05. The slow-margin flow error was 72.75 on 16 cells and 73.47 on 64. The quarter-hour subset gave 55.15 against 52.12 for two stores. Four storms exceeded a field survey flow range.

The four previously published events gave 16.63 m³/s with slow margins against 11.67 with two stores. The constant-width calculation lowered the mean absolute water error to 1.00 million m³ against 1.79 with two stores, but it raised discharge error to 19.55 m³/s. Every calculation closed its internal volume balance within 0.00001 m³.

## Physics

Small rising waves can travel differently from large crests. An area law measured near a gauge misses some storage through the reach. Storage alone did not account for the large water errors.

## Prediction

The surveyed and alternative wave laws failed even with measured upstream flow. The outcomes disfavor using either extreme treatment of the banks as a general replacement.

## Decision

Reject all five replacements. Retain the slow-margin law as a second host for a separate test of water entering between gauges. No change to operations.

## Limitations

The geometry uses sections measured during the first five years of the archive. These years do not independently verify the geometry. The two endpoints cannot identify the bends and low floodplain between them. Larger discharge estimates extrapolate beyond the measured sections.

Numerical closure refers to the cells. The separate outlet adjustment can add or remove water. All inputs along the upstream boundary are measured, which precludes a forecast comparison.

## Reproduction

Use the commands in README.md with the earlier archive and original geometry.json. The field section curves and recorded tests require NumPy.

## Record history

- 2026-12-31 · Registered the protocol before opening new results.
- 2026-12-31 · Reject all five replacements. Retain the slow-margin law as a second host for a separate test of water entering between gauges. No change to operations.

[Evidence and original files](https://tripofisch.com/sturgeon/lab-notebook/cache-flood-20261231.html#evidence) · [Record](https://tripofisch.com/sturgeon/lab-notebook/records/cache-flood-20261231.json)
