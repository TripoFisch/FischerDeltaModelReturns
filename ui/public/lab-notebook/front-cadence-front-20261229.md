# Is the next salt level already visible farther along the channel?

[Sturgeon lab notebook](https://tripofisch.com/sturgeon/lab-notebook/front-cadence-front-20261229.html) · Bay and coastal interfaces · 2026-12-29 · completed

Moving the salt front toward an adjacent gauge helped Port Chicago in March but failed when salinity turned upward in late summer.

## Question

A large March 2018 error persists at Port Chicago despite correcting the tide. Can prelaunch movement along the salt gradient bound the next change in salt supply?

## Method

Use the station-only compound tide as the common reference. Remove fitted oscillations at each station. Estimate the direction of movement from the most recent two 25-hour residual averages and a simultaneous seven-day linear trend. When those agree retain the smaller daily rate. Seek the nearest connected neighbor saltier in a rise or fresher in a decline, requiring earlier coverage, contrast above 5 µS/cm and 3% of the sum, and a path of at most two prior tidal excursions. Use only historical measurements and the static earlier graph.

Test a one-front displacement bounded by that earlier neighbor contrast. Use the slower of travel at 0.25 m/s and the time needed to change by the contrast at the observed rate. Add a corroboration test requiring the earlier neighbor's most recent change to have the same direction and an arrival test with delay before movement. Evaluate reduced amplitude near freshwater, a 50% response, a reversed direction, a single-cycle shift, a local trend without spatial data and a freshening-only version. No inference about actual mass exchange.

Compare all the initial station controls, the direct and earlier-background estimates, adverse changes and all eight launch dates. Use same-station comparisons, every prelaunch delay and scale check, and a separate diagnostic of the observed movement at Port Chicago and its neighbors. Report the largest losses away from the focal site. No data from the later observed trajectory may enter a prediction.

## Measured

Require lower full and first-five-day mean error in both years and no decision resting on one date or one site. Compare omission ranges and station support. An improvement driven only by the March error cannot support promotion.

Stop on a digest, station, clock, unit or support mismatch. Preserve adverse changes, missing records and excluded gauges. Freeze controls and candidate formulas before looking at outcomes. No choice of a production method from these tests. There is no 2017–18 QUAL or Sturgeon hydraulic run available here. Keep all comparisons separate from the earlier 2026 conditional replays.

## Results

The static network reproduced 129 earlier path lengths to within 1 mm. At Port Chicago, both the weekly and most recent daily changes pointed toward fresher water at Mallard Island on all three qualifying 2018 launches. The March 18 fortnight error fell from 6,126 to 4,229 µS/cm but remained above holding at 3,393. Several later cycles had insufficient readings to establish the exact time of the drop.

On August 18, the last 25-hour mean at Port Chicago was 13,799. The seventh observed cycle averaged 19,285. Following the earlier decline increased RMS from 3,596 to 5,670. On September 1 the earlier decline also reversed and forecast error went from 1,726 to 3,341.

Across 282 station starts, the movement increased the first five days from 230.56 to 245.95 and the fortnight from 302.26 to 337.59. Only 53 fortnight cases improved and 82 worsened by over 5%. Removing any one launch still left a mean loss of 22.19 to 49.39. Outside Port Chicago the biggest increases were NSL on September 1, 2018 at 1,055.61, GZL at 1,007.12 and Mallard at 981.03 on August 18, 2018.

The half response reached 317.75, travel delay 335.95, a simultaneous decline or rise at the neighbor 334.30, tidal attenuation 338.25 and a local one-cycle shift 309.11. Reversing the adjustment scored 295.20 but made 69 cases more than 5% worse. The direction test failed.

## Physics

A path and a past gradient alone cannot establish which water will reach a gauge. The nominal graph omits historical operating states and the observed sign can change during a fortnight. This is a station diagnostic without a salt mass budget.

## Prediction

The apparent March repair failed both by year and outside Port Chicago. A matching regional decline did not protect later launches.

## Decision

Reject the movement rule. Seek a separate directional supply indicator, with an observed travel window and evidence of when the source changes.

## Limitations

The six extra forecast shapes are exploratory. The March error was already identified and the current graph is a nominal connectivity model, without historical gate state.

The base is 17a83e937d5fdd7b732e168197863c0315de07a4. Only the 2017 and 2018 CDEC spring and late summer conductivity archives are in scope. Use the April 1 and September 1 issue clocks and the same archive 14 days earlier, March 18 and August 18. The two target intervals meet without overlap. Use a fixed eight-hour shift from local labels to UTC and test one hour earlier as a convention check. Forecast quarter hours 1 through 1344. No other field windows, 2022 or 2023 sensors, protected data, outside requests or solver runs. All later weeks were used in other studies. The earlier weeks may have supplied history there. Treat the eight as calendar transfers for this method, not untouched observations.

## Reproduction

Run quickcheck.py for the compact numerical audit, then use the linked replay guide for the complete computation. The input index records public sources and quality constraints. The guide distinguishes the commands that use public evidence alone.

## Record history

- 2026-12-29 · Registered hypotheses, calendar and acceptance rules before the calculation.
- 2026-12-29 · Reject the movement rule. Seek a separate directional supply indicator, with an observed travel window and evidence of when the source changes.

[Evidence and original files](https://tripofisch.com/sturgeon/lab-notebook/front-cadence-front-20261229.html#evidence) · [Record](https://tripofisch.com/sturgeon/lab-notebook/records/front-cadence-front-20261229.json)
