# Can the connected channels explain where the Delta salt forecast drifts?

[Sturgeon lab notebook](https://tripofisch.com/sturgeon/lab-notebook/delta-dispersion-20261231.html) · Forecast verification · 2026-12-31 · completed

Transferring the relative change in salt helped at Holland Cut, but the same rule hurt Bacon Island and Dutch Slough. The local forecast trend remained stronger on the 23-gauge network.

## Question

Does a network calculation of slow changes at adjacent conductivity stations improve upon the local concentration trend at Holland Cut, Bacon Island and Dutch Slough?

## Method

Use the frozen Delta conductivity rows in salt-slow-20261231. The same archive has already been examined. Reproduce its issue-time histories and test the alternatives on exactly the same stations and targets. Build and seal all forecasts using only the start histories, issued model trajectories and a single channel geometry snapshot. The snapshot is a retrospective description of the system, not proof of what geometry every older release used. Do not access the observation store until the seal is complete.

Build the stationary limit of a dispersive channel network. Give each segment conductance proportional to width times the mean depth at zero datum times dispersion length divided by channel length. The common absolute flow speed cancels in this limit. Exclude gated channels, conceptual upstream arms without bed and width, external water and pools. Treat the first encountered other measured channels as boundaries and compute their harmonic weights separately for every forecast launch. Use channel centres consistently. Exclude the receiving station from its own boundary set. Require at least two contributing donors with aligned targets, the same nominal time, model release and actual publication. Use the strict local trend everywhere else. Check that weights are nonnegative, sum to one and reproduce a constant.

Test four alternatives on the same targets. Transfer the weighted changes of the strict slow forecast directly. Independently, restore exchange between openings of the connected ungated main pools by treating each as perfectly mixed, excluding floodplain subcells. Third, use changes relative to each donor's initial concentration instead of absolute changes and restore the receiving concentration scale. Fourth, route the weighted absolute changes through one well mixed store with a 25-hour turnover, integrating a linear transition between available forecast targets. This is one tidal day as a mechanism test and not a measured residence time. Keep the original tide in every approach. Refuse missing periods, negative salt or changes to starting history. Do not tune links using errors.

Use the original matched 14-day, day 14, three-day and latest single-day samples, including the all-starts sample separately. Report root mean square and mean absolute errors by station, station median and pooled absolute error on the full network, losses and wins against the original issued forecasts, the last available reading, DSM2 and the strict local trend. Check extreme concentrations and exact-time readings. Require a lower full-period median and pooled absolute error than the strict trend, improved full-period error at all three focus gauges, no individual gauge worsening over ten percent, and no median worsening on day 14 or the later three and one day samples. Require at least five distinct full-period starts at each focus gauge and a new forward period before considering an operational change. Do not infer conserved volume or mass from a concentration interpolation.

## Measured

Conductivity in µS/cm on both archived forecast versions and verified earlier gauge histories.

Source weights on channel centre lines, unavailable pair counts, publication time checks and the number of starts and unique measurement times behind each result.

## Results

Rebuilt all 531 eligible conductivity histories and reproduced 791 station scores plus 210 network summaries. The experiment used 530 channels with positive depth, width and dispersion length. Ninety-six starts lacked a suitable set of donors. Four synthetic tests passed, including the check that a more distant source cannot bypass an intervening measurement on a single path.

The full 14-day group had 12,887 comparisons across 23 gauges. Median error was 79.76 µS/cm for Sturgeon as issued, 79.75 for DSM2, 46.68 for holding and 25.13 for the local research trend. The transferred signal gave 63.21, the pool limit 63.12, relative change 36.04 and the one-day store 57.19. None lowered both median and pooled error.

Relative change helped Holland Cut from 48.23 to 39.11 µS/cm over nine starts. It worsened Bacon Island from 13.13 to 15.99 on a single start, and Dutch Slough from 94.67 to 115.52 over ten. For the Bacon Island network that included Highway 4, the Holland Cut weight was 57.1%. This is a static sensitivity, not the fraction of water that came from the north.

The relative method lowered the later three-day median from 25.46 to 17.03 µS/cm while raising pooled mean absolute error from 164.80 to 205.42. The stored change lowered the latest all-start median from 28.23 to 26.09. Holding was closer at 19.58. All four alternatives raised the full-period median on exact-time readings. All four missed the decision criteria.

## Physics

Dispersion alone gives normalized influence but cannot recover directed flow. Fully mixing three pools changed the open-network median by less than 0.1 µS/cm. Missing initial histories changed which gauges appeared as boundaries. The result does not rule out storage and exchange within a pool.

## Prediction

No incoming-signal method improved all three priorities. Sparse evidence at Bacon Island prevents a reliable seasonal comparison. The strict local trend is a historical research calculation. It is not the published forecast.

## Decision

Reject a general transfer of neighboring forecast changes. Test whether older, strictly time-stamped gauge histories can extend coverage, and separate local exchange from a persistent shared salt supply. Keep the issued model and scorecard unchanged.

## Limitations

Channel averages are represented at centres, not necessarily at the gauge position. Equal absolute speed is a deliberate stationary limit. Channel reversals, changes in water level, dispersion and local discharges can alter these paths. The gates and mixed-pool alternatives supply bounds, not observed gate operations.

Selection and nominal-start availability differ from the public half-day sample. Overlapping starts and repeated targets are not independent. The results cannot be substituted for the actual issued scorecard.

## Reproduction

Follow README.md. Use the two frozen trajectory sets, original ledger and channel geometry identified in receipt.json. Regenerate the forecast file before running the separate observation evaluator.

## Record history

- 2026-12-31 · Recorded the comparison, prior inputs and decision criteria before evaluating outcomes.
- 2026-12-31 · Reject a general transfer of neighboring forecast changes. Test whether older, strictly time-stamped gauge histories can extend coverage, and separate local exchange from a persistent shared salt supply. Keep the issued model and scorecard unchanged.

[Evidence and original files](https://tripofisch.com/sturgeon/lab-notebook/delta-dispersion-20261231.html#evidence) · [Record](https://tripofisch.com/sturgeon/lab-notebook/records/delta-dispersion-20261231.json)
