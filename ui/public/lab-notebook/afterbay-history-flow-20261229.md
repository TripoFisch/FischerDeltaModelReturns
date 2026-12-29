# How much can release changes tell us about the next week's outlet heating?

[Sturgeon lab notebook](https://tripofisch.com/sturgeon/lab-notebook/afterbay-history-flow-20261229.html) · Historical outlet thermometer · 2026-12-29 · completed

Discharge changes give a tiny improvement over yesterday's high at day 14. A simple weekly average does better overall.

## Question

Does contemporaneous or antecedent outflow help describe temperature changes in a year not used to fit the response?

## Method

Conditional on daily discharge and temperature coverage, evaluate correlations both in seasonal levels and first differences and compare prior-only forecasts for May–July. Fit lagged daily maximum changes from preceding flow changes in 1987 only. Compare repeating the prior seven highs against a three-day damped trend, a discharge-conditioned response and an alternative with a nonlinear or asymmetric residence-time adjustment. Freeze before evaluating 1988 and 1989. Use 14-day histories and horizons, previous daily records only. Repeat allowing a reporting day of delay.

## Measured

Require agreement across both later years and better results than holding for the final forecast week and day 14 individually. Hindsight associations do not establish an operating rule or issued forecast.

## Results

On 79 starts in each year the 1987 flow fit lowers day-14 maximum temperature error from 2.775 to 2.767°C in 1988 and 3.134 to 3.128°C in 1989. The seven-day average scores 2.770 and 3.050°C.

For days 8–14 the average beats the flow fit in both years, including the extra reporting delay. In 1989 the flow fit cuts misses from 15 to 14 but adds two false calls. The damped trend and asymmetric response are inconsistent.

## Physics

Discharge can influence turnover and source mixing. The lagged response is too weak to establish either mechanism.

## Prediction

The simple flow fit passes the narrow last-day and last-week comparison to yesterday in both years. The tiny gains lack support against stronger baselines and are much smaller than the reported temperature steps.

## Decision

Keep the weekly mean high as an additional research control and decline a flow correction for the modern river.

## Limitations

Historical upper Feather outlet only. The original USGS water-year report describes station 11406920 on the outlet channel, separate from reservoir station 11406870 and the modern CDEC gauge below the confluence. Use water temperatures and, where available, discharge in calendar years 1987 through 1989 only. No use as a current forecast control. Three years of overlapping summer predictions do not establish modern release behavior or fish distribution.

The 1988 and 1989 annual high temperatures appeared in station reports viewed before the forecast comparison. The issue dates and actual recording latency are hypothetical. Forecasts and successive weeks overlap.

## Reproduction

Use python -B verify_final.py public for the public artifacts and the exact numerical instructions in reproduce.md for checks against earlier archives.

## Record history

- 2026-12-29 · Registered the comparison before evaluation.
- 2026-12-29 · Completed the registered checks and saved the comparisons and research decision. No operational change.

[Evidence and original files](https://tripofisch.com/sturgeon/lab-notebook/afterbay-history-flow-20261229.html#evidence) · [Record](https://tripofisch.com/sturgeon/lab-notebook/records/afterbay-history-flow-20261229.json)
