# When a gauge goes quiet, can nearby water explain the change?

[Sturgeon lab notebook](https://tripofisch.com/sturgeon/lab-notebook/bay-water-memory-20261231.html) · Forecast verification · 2026-12-31 · completed

During simulated gauge outages, using the change at connected stations beat holding the last salt value at all 15 gauges. The method needs observations elsewhere during the outage.

## Question

Can we borrow changes from connected gauges while keeping the local salinity or temperature difference that existed before the gap?

## Method

Use November 5 through December 29 Pacific standard days and the December 31 station snapshot. Hold December 17–29 apart as the previously studied period. Test every salt and temperature site available in the prior graph experiment, restoring Pier 15 only as a check. Never take observations from a check station as donor signals. Withhold donors sharing the target vertex as well. Require 18 observed hours on each sensor-day. Test 14-day artificial gauge outages starting every three days from November 12 and ending no later than December 29. Require the last pre-gap daily mean and five paired days out of the prior seven. Report coverage and errors by site, depth-independent check group, lead band and period.

Compare holding the last complete day with each day's spatial estimate from inverse-distance, uniform-depth and depth-weighted connected paths. For each method add either the median pre-gap local difference over seven days or only the final pre-gap difference. Also test an adjustment bounded to the prior local seven-day range. All differences freeze strictly before the gap. Forbid the use of any target measurement within the gap. Repeated windows are dependent. Repeat the score once per distinct target-day, keeping the oldest eligible start.

This tests spatial recovery during a gauge outage using contemporaneous observations elsewhere. It cannot be presented as an issued forecast. Require gains against holding and the corresponding unadjusted spatial method in both periods and independent stations with no station regression above 5% to proceed to a forecast candidate. Keep observations and existing published scorecards unchanged.

## Measured

RMS error across eligible stations in practical salinity units and degrees Celsius. Station counts, station-days, time blocks and performance at independent checks.

## Results

With 12 overlapping 14-day outages per site, 2,291 of 2,443 available salinity comparisons qualified. The equal-station RMS error fell from 0.978 psu holding the last daily mean to 0.608 when transferring changes through an equal-depth graph. Using absolute levels on the same graph gave 1.607. Keeping the last local difference beat the seven-day median difference, which gave 0.963.

The corresponding depth-weighted change rule gave 0.609 psu. It improved all 15 salt stations against holding. Error fell from 0.986 to 0.380 at Collinsville, 0.997 to 0.234 at Mallard Island, 1.183 to 0.422 at Port Chicago and 1.842 to 1.600 at China Camp. At the two independent gauges the combined error went from 1.344 to 1.166. Early and late errors went from 0.922 and 1.187 to 0.593 and 0.640.

Counting only the oldest eligible start on 669 distinct salt station-days, the depth-weighted result went from 1.134 to 0.655 psu. Station 11162765 still missed the 5% guard against the stronger control by 1.3 percentage points. The equal-depth method missed it at three sites.

For temperature, 3,131 of 3,283 comparisons qualified at 20 stations. Transferring depth-weighted changes cut error from 1.147 to 0.371 °C, compared with 0.856 for transferring levels. The seven independent gauges went from 1.058 to 0.542. The offshore buoy 46026 went from 0.630 to 0.646 and three gauges regressed by over 5% against a control across the full sample. Four synthetic tests passed.

## Physics

An initial local difference preserves a stable cross-channel or sensor-depth offset. Connected stations can then describe a shared change in water properties. They cannot resolve every marsh or open-ocean response.

## Prediction

These are simulated gaps with same-day observations from other stations. Future measurements were never used as predictors at the target or at its shared mesh vertex. A real forecast must replace future neighboring measurements with predictions available at issue time.

## Decision

Test the last local difference on opening-day forecast inputs and earlier issued neighboring predictions. Keep artificial gap estimates out of observations and public verification. Do not promote an operating change.

## Limitations

This is an artificial outage with observations from elsewhere in the same day. Real feed delays and forecasts of the neighboring water are separate questions.

## Reproduction

Run memory.py with the frozen 20261231T0115Z native cycle directory, the accompanying December 31 station snapshot and an output JSON filename. Use the same Python environment and study tree as bay-supply-graph. Run pytest on test_memory.py.

## Record history

- 2026-12-31 · Recorded the comparison, prior inputs and decision criteria before evaluating outcomes.
- 2026-12-31 · Finished the artificial outage study and retained the signal for an issue-time test only.

[Evidence and original files](https://tripofisch.com/sturgeon/lab-notebook/bay-water-memory-20261231.html#evidence) · [Record](https://tripofisch.com/sturgeon/lab-notebook/records/bay-water-memory-20261231.json)
