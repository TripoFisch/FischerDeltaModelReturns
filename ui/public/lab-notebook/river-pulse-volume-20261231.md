# Can we adjust the time a river pulse arrives without losing any of its water?

[Sturgeon lab notebook](https://tripofisch.com/sturgeon/lab-notebook/river-pulse-volume-20261231.html) · Forecast verification · 2026-12-31 · completed

Keeping each pulse’s sampled volume while shifting its timing beat CNRFC at thirteen of fourteen stations. Only seven gains exceeded 1%. Average absolute error rose slightly against our previous experiment and three locations deteriorated on day one.

## Question

Did reducing the size of the predicted flow change cause the failures in the earlier agreement trial?

## Method

Use the unchanged river-wave-consensus records, all fourteen inland stations and original agency files. Use the earlier change trial as the reference. No use of gauge readings after issue for prediction. Assign each target the interval between neighboring time midpoints, cutting blocks at the first and last target. Work with contiguous intervals of shared guidance up to 48 hours, at least four samples and no gap greater than six hours. Keep other targets unchanged, including the extension after the agency stops.

First project the former travel-window proposal onto the nearest nonnegative curve with the control volume. Second redistribute water between adjacent samples only where a change in timing between issues can explain their difference. At most one quarter of each neighbor difference may cross an interface. Third match equal fractions of water above each trajectory's minimum to estimate the displacement of the wave. Move the newer excess halfway toward the earlier timing, limiting movement to six hours and respecting the same volume. Use only nonnegative curves and leave flat signals alone. These tests use sampled volumes and do not establish hydraulic conservation inside an unobserved reach.

Check constant inputs, single pulses, sparse sampling, nonnegative transfers and relative closure within one part in ten billion. Require lower median station error and pooled absolute error on shared, early and later records than the change trial and released Sturgeon. Keep at least as many shared station wins against CNRFC. Protect day one, both later tails and the long range against more than 5% median losses. Report any station loss above 10% and the latest prediction per reading. Reject the model change without fresh starts and physical routing tests.

## Measured

Same published clocks and units as river-wave-consensus. Preserve every eligible gauge, agency horizon and observation.

## Results

The trial preserved the sampled volume within 1.2 parts in a quadrillion on 1,638 blocks containing 26,754 predictions. Moving equal portions of each wave could concentrate water enough to increase the peak by 26.5%. The other methods did not raise the within-block peak.

On 18,071 matched readings, median station errors were 3.136 m³/s for CNRFC, 3.114 for the public forecast, 2.970 for the change trial and 2.964 after restoring volume to the timing trial. The adjacent transfer scored 2.970 and moving equal portions of the pulse scored 3.010.

Restoring volume improved on CNRFC at thirteen of fourteen stations. Six advantages were below 1%, including one of just 0.00045 m³/s. The loss at 11390500 was 0.022 m³/s. Counting only the latest start per reading reduced the wins to twelve.

The new projection increased pooled absolute error from 3.326 to 3.328 and from 1.483 to 1.489 in the early sample. Day-one errors increased more than 10% at 11290000, 11303000 and 11425500 against the earlier change trial. No method cleared every gate.

## Physics

Each sampled pulse kept its own water, but the free endpoints could exchange unaccounted volume across block edges. No full-reach balance is established.

## Prediction

The projection was promising on typical station error. Some apparent wins are too small to infer an advantage over uncertain gauges. The latest-forecast and early-horizon checks limit the conclusion.

## Decision

Do not adopt any of the three. Test a projection with fixed endpoints and narrower observation windows to avoid moving water across block boundaries or across the first forecast day.

## Limitations

The comparison revisits earlier December development dates. A gradually shifting pulse can be a real change in timing or a model error. The available data do not measure an independent reach storage volume.

## Reproduction

Run the paired archive and projection checks in README.md. See stations.csv for each difference and checks.json for disqualifying tests.

## Record history

- 2026-12-31 · Recorded the comparison, prior inputs and decision criteria before evaluating outcomes.
- 2026-12-31 · Do not adopt any of the three. Test a projection with fixed endpoints and narrower observation windows to avoid moving water across block boundaries or across the first forecast day.

[Evidence and original files](https://tripofisch.com/sturgeon/lab-notebook/river-pulse-volume-20261231.html#evidence) · [Record](https://tripofisch.com/sturgeon/lab-notebook/records/river-pulse-volume-20261231.json)
