# How fast should an initial temperature adjustment wear off?

[Sturgeon lab notebook](https://tripofisch.com/sturgeon/lab-notebook/bay-thermal-renewal-20261231.html) · Forecast verification · 2026-12-31 · completed

Keeping only the temperature adjustment supported by both local and neighboring forecasts cut first-two-day error from 0.608 to 0.519 °C. The effect faded by the second week.

## Question

Can a forecast keep its own local swings and forget the initial station offset as the water changes?

## Method

Use the same 50 station issues as bay-issued-memory. Rebuild each signal from the measured 25-hour mean in the earlier sealed history and the first 25 hourly readings of the issued forecast. Reproduce the issued, local and distance results before evaluating alternatives. Keep the unmodified forecast in every calculation. Keep the temperature measurement or an error at the current target out of every predictor.

First let the local mean adjustment decay exponentially over one tidal day of 24.8412 hours. Then replace the time clock by the largest excursion of a trailing 25-hour mean from the original forecast mean, scaled by the first 25-hour forecast range. Decay exponentially over one such excursion with no return once it has worn off. Interpolate only from the issued forecast up to the target to calculate the rolling mean. A flat initial release carries no adjustment for this trial. As a different mechanism, move toward the regional prediction only by the part of the local and regional corrections that agrees in sign and is smaller in magnitude, with the tidal-day decay. Finally try an uncertainty rule. Treat the local and regional disagreement as forecast uncertainty and use the first-day variance divided by that variance plus squared disagreement as a local correction weight, with the same tidal-day decay. All alternatives are diagnostics, not estimates of a physical residence time.

Measure paired RMSE by site, independent stations and lead bands. Require improvement against release and holding over early and late leads with no site over 5% worse than the stronger control. Also verify the oldest publication per measured station time. Do not select a time scale after looking at the errors.

## Measured

Paired temperature RMS errors and the largest change at any station.

## Results

The replay reproduced all original temperature controls at 4,713 paired forecasts across nine sites. Withholding an adjustment when local and regional changes disagree, then letting it fade over one tidal day, reduced full-period error from 0.9101 to 0.8815 °C. The single clock gave 0.8844. The water-change clock gave 0.9123 and the variance rule 0.8883.

The shared adjustment improved seven of nine sites and all four independent checks, reducing the latter from 1.0974 to 1.0458 °C. It moved Richmond from 0.537 to 0.397 and China Camp from 1.780 to 1.699. The largest full-period loss was 0.12% at Mallard Island. On the earliest publication for each reading the improvement narrowed from 1.0153 to 1.0033.

Days 1–2 improved 14.7% overall, days 3–7 improved 0.26%, and in week two the difference was under 0.00001 °C. At Alameda the first two days worsened 5.20% against the better control, above the station limit on that lead band. The early station risk and negligible week-two change limit the result.

Three tests checked sign disagreement, bounded size, flat input and the absence of later targets in the water-change clock.

## Physics

A short relaxation can preserve the local temperature cycle without assuming that a measured offset persists after the water changes. The clock based only on modeled thermal excursion could leave that offset in place too long.

## Prediction

The early gain is promising on matched archived publications. The two-week score is driven by the first days. This experiment gives no evidence of a meaningful improvement in the second week.

## Decision

Retain the shared adjustment for a prospective check. Keep the released forecast unchanged. Track Alameda separately on days one and two.

## Limitations

The three output controls and target coverage are known. A subsequent independent forecast would be required.

## Reproduction

Run renew.py with the same scoring snapshot and native geometry as bay-issued-memory and a new output JSON path. It checks the prior study before scoring. Run pytest on test_renew.py.

## Record history

- 2026-12-31 · Recorded the comparison, prior inputs and decision criteria before evaluating outcomes.
- 2026-12-31 · Finished the time-limited adjustment experiments. Retain the sign-agreement method as a private short-lead candidate only.

[Evidence and original files](https://tripofisch.com/sturgeon/lab-notebook/bay-thermal-renewal-20261231.html#evidence) · [Record](https://tripofisch.com/sturgeon/lab-notebook/records/bay-thermal-renewal-20261231.json)
