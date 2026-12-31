# When does a salt front reach the shallow water?

[Sturgeon lab notebook](https://tripofisch.com/sturgeon/lab-notebook/bay-front-transport-20261231.html) · Bay and coastal interfaces · 2026-12-31 · completed

At Antioch, two starts without upstream readings accounted for 97.45% of squared salt error in a replay. Carrying the earlier freshwater background reduced the error markedly. The timing of the salt changes remains difficult.

## Question

Can nearby gauges time a three-hour change in the water at an unmonitored location?

## Method

Hold out one location and both independent check stations, fit tides at the other stations using earlier receipts, then compare the same clock and water paths across three transfer mechanisms.

Connect the native Bay mesh to the Delta at 22 supported crossings. Separate the average incoming salt supply from the tide, then test whether local shallow-water exchange preserves a salt difference.

## Measured

Eleven historical starts in December 2026 covered up to 48 hours each. Fifteen gauges at fourteen mapped nodes supplied 4,165 distinct salt readings, 4,166 temperatures and 313 qualifying rises or falls in salt. Each station had equal weight in regional mean squared errors.

## Results

On the original sensor inputs, moving each predicted tide to the target's water-level phase brought error in three-hour salt changes down from 1.52 to 1.40 psu. Adding verified prior publications reduced direct Bay interpolation error from 4.79 to 3.78 psu. The corresponding temperature residual improved from 0.546 to 0.526 degrees Celsius.

Adding the upstream background and using local tide phase brought regional salinity error down to 2.62 psu. On 26 and 28 December every upstream gauge was excluded by a six-hour age limit. Those two starts contributed 48 of the 284 Antioch measurements and 97.45% of its squared error.

Allowing older information only for the slowly changing background lowered Antioch error from 4.59 to 0.80 psu, Collinsville from 4.13 to 1.15 and Mallard Island from 3.11 to 1.29. The tidal signal still required newer observations.

Renewing a shallow-water anomaly on the local exchange timescale reduced regional error to 1.85 psu. It improved absolute error at 12 of 15 stations against the earlier-receipt Bay graph. Timing improved from 202 to 205 of 313 events within three hours, but the two independent sites fell from 17 to 15 of 41. All 11 quiet windows still produced false alarms.

## Physics

The steady channel and mesh exchange preserves a uniform concentration. Passing upstream tidal swings as well as freshwater supply caused more missed events. A steady exchange graph cannot represent the changing river discharge.

## Prediction

Background supply accounts for most of the improvement. Three-hour change errors worsened by more than five percent at both piers, and the independent timing check failed.

## Decision

Leave all operating and already sealed forecasts unchanged. Test the slower freshwater clock through new rapid river changes, and separate the two pier locations before considering a model change.

## Limitations

This is a repeated historical comparison with entire sites withheld. The numerical source fields lack original retrieval clocks. There was no matched competitor forecast, full 14-day test or independent season.

Pier 15 and Pier 17 share a mesh node. The longer background rule allowed up to twelve hours in principle, but required data coverage limited the latest measurement's age to nine hours. Gauge errors and differences between point and channel averages remain unresolved.

## Reproduction

Run checks.py in the linked experiment folder for the public score and receipt checks. The study guide gives the full order of the four separate prediction and verification stages. A private replay reproduced all 1,320 numerical rows and their scores.

## Record history

- 2026-12-31 · Registered the across-site arrival test before predicting or evaluating any times.
- 2026-12-31 · Registered earlier station receipts, displacement phase and semidiurnal event sensitivity after inspecting the initial results.
- 2026-12-31 · Registered Delta exchange at the native intersections after observing the collapse to the same donor weights at three eastern sites.
- 2026-12-31 · Registered an alternative clock only for the incoming background, plus shallow-water memory tests after inspecting the joined results.
- 2026-12-31 · Completed the four stages, reproduced all sealed numerical rows and retained the existing model after checking timing and independent gauges.

[Evidence and original files](https://tripofisch.com/sturgeon/lab-notebook/bay-front-transport-20261231.html#evidence) · [Record](https://tripofisch.com/sturgeon/lab-notebook/records/bay-front-transport-20261231.json)
