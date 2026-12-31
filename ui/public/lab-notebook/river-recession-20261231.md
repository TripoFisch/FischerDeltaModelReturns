# What happens when the river forecast ends on a falling wave?

[Sturgeon lab notebook](https://tripofisch.com/sturgeon/lab-notebook/river-recession-20261231.html) · Forecast verification · 2026-12-31 · completed

Continuing to drain a falling river reduced the average absolute error after the agency stopped by 3.4%. It did not close the fourteen-day gap to holding the starting measurement.

## Question

Can we keep water draining toward day fourteen instead of freezing the last upstream forecast?

## Method

Use exactly the expanded river-duplicate-columns archive. Keep the original daily timing trial and every forecast through the last actual agency hour unchanged. Never extend the agency score. Treat the monthly replays and late-November arrivals separately, applying the same observations and coverage thresholds. Use every station, with a separate diagnostic for Cache Creek. These are retrospective experiments. Archived agency fields and the initial reading in the preceding study are the only forecasting inputs.

Use the final three six-hour mean discharges a day apart. Require two successive falls, positive flow at the end and a final value below the earlier means. Estimate a fractional daily decline by the ratio of the first and last mean over two days. A linear reservoir extrapolates exponential decline from the terminal forecast. A second reservoir uses a discharge rate proportional to flow raised to 1.5 with the same initial slope. A third retains the earlier measured base whenever the release rose above that reading. It drains only the excess using the smaller of the two daily fractional declines in the power-law solution. Preserve all other tails and never allow a negative flow.

Require smaller median station root mean square error and pooled absolute error than the frozen tail both after agency coverage and over fourteen days. Require lower full-period median error than holding the initial gauge reading, improvement at a majority of exposed locations and no station error increase above 10% over the full period. Report the effects on each season, the two Cache Creek stations, the largest miss and the separate receipt cohort. Never change a published forecast. Test a declining, static and rising wave, the two analytical limits and exact continuity.

## Measured

Hourly discharge in cubic metres per second over the late interval and the full fourteen days.

The latest eligible station reading is an additional comparison. Agency errors apply only before its forecast ends.

## Results

On the seasonal archive 54 of 152 predicted starts showed a falling signal. Only 13 changed with the additional initial-flow floor. After checking later observations, the first two methods helped nine of thirteen exposed locations. All 208 original station controls reproduced. The first attempt at reporting stopped because a shared-window scoring routine required an agency forecast after its last hour. We retained all locked forecasts and reported the extension alone.

Over 15,528 late observations, median error was 37.860 m³/s for the frozen endpoint, 37.793 for the exponential, 37.796 for the power law and 37.860 for the protected base. Average absolute error fell from 32.760 to 31.632 with the power law. Its full-window median fell only from 24.823 to 24.796. Holding gave 22.936.

The exponential rule reduced spring late error from 33.678 to 23.516 m³/s, but raised winter error from 50.403 to 50.427. Late errors at Cache Creek dropped from 27.097 and 26.600 to 26.962 and 26.314. Holding was closer at both. Every method still missed by 1,528.61 m³/s at Bend Bridge on the December 9, 2025 start.

The three late-November starts with gauge receipts gave smaller late median error for the exponential rule but higher pooled absolute error, 5.382 versus 4.911 m³/s. The model could still be worse on the very events where accuracy matters most.

## Physics

The reservoir approximation prolongs a recession already under way. It cannot anticipate a new storm, an upstream diversion or a change in reservoir release.

## Prediction

No candidate passed the fourteen-day comparison with holding the starting reading. The difference in full-period median error was small despite seasonal gains.

## Decision

Do not replace the forecast. Look for changes in upstream supply that were predictable before the start, especially the December Bend Bridge event.

## Limitations

The seasonal data have been inspected during the coverage study. Overlapping starts and measurements are not independent. This tests plausible release shapes without a basin storage measurement or a forecast of later rain or operations.

## Reproduction

See README.md and the two independent commands there. The model seal excludes measurements beyond the issue. Use cases.csv for the largest individual errors and seasonal detail.

## Record history

- 2026-12-31 · Recorded the comparison, prior inputs and decision criteria before evaluating outcomes.
- 2026-12-31 · Do not replace the forecast. Look for changes in upstream supply that were predictable before the start, especially the December Bend Bridge event.

[Evidence and original files](https://tripofisch.com/sturgeon/lab-notebook/river-recession-20261231.html#evidence) · [Record](https://tripofisch.com/sturgeon/lab-notebook/records/river-recession-20261231.json)
