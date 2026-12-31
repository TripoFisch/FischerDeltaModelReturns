# Can we give a useful range for salt two weeks ahead?

[Sturgeon lab notebook](https://tripofisch.com/sturgeon/lab-notebook/delta-salt-bands-20261231.html) · Forecast verification · 2026-12-31 · completed

Removing the tide from recent gauge changes gave much tighter ranges on day one. Those same ranges missed too many observations in a later set of one-day forecasts. They were also too wide at most stations on day fourteen.

## Question

How often would three ranges made from past gauge records have contained the next salt readings, and how wide would they have been?

## Method

Keep the exact historical forecasts from delta-river-turnover-20261231, with the excess rule wherever available. Use only issue-time station histories reconstructed by the existing receipt checks. Require the forecast, an eligible hold, at least 100 past readings and a tidal fit. For each future time convert the lead from the most recent observation to the nearest hour. Round the older readings to the nearest hour relative to the same origin, then take medians within each hour. Do not bridge missing hours. Require at least 100 pairs at that lag. Freeze all ranges before checking future readings.

Set the half width of a 90% range to the historical 90th percentile of absolute deviations from the station median. Compare that simple estimate with the 90th percentile of absolute changes at the same lag. As a second alternative remove the fitted tidal oscillation before taking those changes. Use the existing historical fit at each station. Bound the lower end by zero. Use the same central prediction, targets and gauges in all three tests. Keep the measured quantities apart.

Show station coverage, the typical width and an interval score equal to width plus twenty times the distance outside the range. Report the fraction below and above it. Include the number of matches left out. Report every day of the original fourteen separately, all fourteen together, and later three-day and one-day windows apart. Weight stations equally for the summary. Also check the effect of giving each distinct observation the same weight. Compare coverage with 90%. Require mean station coverage within five percentage points at both weights and lower scores than the static range at a majority of gauges for days 1 and 14, the full period and both later windows before advancing an alternative. Do not average salinity and conductance or tune to these dates.

## Measured

Percent of matched observations inside the proposed range, missing pairs, mean width and mean interval score in the station variable.

## Results

The lock preserved 75,590 possible targets on 790 station starts. The full-period check retained 45,460 of 51,890 conductivity matches and 4,158 of 4,528 salinity matches. Other pairs had no supported range.

On day one the range after removing tides contained 94.6% of conductivity readings, averaged across gauges. Mean width fell from 869 to 509 µS/cm and 22 of 23 gauges improved their interval score.

On day fourteen that method covered 93.7% but widened the range from 866 to 1,027 µS/cm. Only five gauges improved. In the later one-day group coverage fell to 77.4%, including 16.7% below the low estimate.

The raw change range passed 2 of 10 conductivity checks and the range after removing tides passed 4 of 10. Neither passed any of the ten salinity checks because neither improved both stations. The two ways of weighting repeated readings agreed on which tests passed.

## Physics

Tides produce changes that can be forecast. Treating the whole swing as unpredictable exaggerates the range. Removing a fitted tide leaves changes from freshwater, weather, unresolved motion and measurement noise. Those changes can differ between periods.

## Prediction

Test a 90% range for each measured quantity and require better interval scores on a majority of its stations in all five windows.

## Decision

Withhold these ranges from the live scorecard. Test whether changes in the strength of recent fluctuations explain the misses. Preserve the original point forecasts.

## Limitations

Historical tests overlap and these dates informed the earlier central forecast. The proposed 90% level is a target. It has no guaranteed probability for an individual forecast. Repeated measurements and serially correlated tides limit the independent evidence.

## Reproduction

Use the locked turnover forecasts and original publication ledger. Follow README.md to regenerate the historical ranges, check their digest and run the scorer.

## Record history

- 2026-12-31 · Recorded the comparison, prior inputs and decision criteria before evaluating outcomes.
- 2026-12-31 · Withhold these ranges from the live scorecard. Test whether changes in the strength of recent fluctuations explain the misses. Preserve the original point forecasts.

[Evidence and original files](https://tripofisch.com/sturgeon/lab-notebook/delta-salt-bands-20261231.html#evidence) · [Record](https://tripofisch.com/sturgeon/lab-notebook/records/delta-salt-bands-20261231.json)
