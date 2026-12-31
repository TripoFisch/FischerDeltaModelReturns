# Can the two ends of a strait move together without inventing a tide?

[Sturgeon lab notebook](https://tripofisch.com/sturgeon/lab-notebook/strait-pressure-memory-20261231.html) · Forecast verification · 2026-12-31 · completed

Keeping the most recent difference between the seas preserved the best simple pressure estimate. It still missed the northern level by too much to lengthen the Bosporus run.

## Question

Does splitting common water level from the difference driving flow help when tidal extrapolation fails at the Bosporus?

## Method

Use only the eligible December 17 start from the earlier boundary trial. Both source series are model boundary proxies. Match timestamps at both ends, score the level at each end and their north-minus-south difference. Use only the previous 14 days to initialize alternatives. Use the same days 3–14 and compare with holding both ends, repeating the solar day and repeating the lunar day.

First keep the common level at its latest value and set the pressure head to the preceding 25-hour mean. Then keep the head at its last observed value and set the common level to the 25-hour mean. Separately continue the two slow means over 25 hours and over 72 hours. Finally test a one-tidal-day exponential relaxation of the latest common level and difference toward the three-day mean. Do not extrapolate a trend. Require error at both ends and in the head to be within 5% of the best simple control for a network test. Keep the sea provider's own forecast for its entire duration.

## Measured

Matched proxy levels and pressure head expressed as metres of water.

Errors separately for days 1–2 and 3–14.

## Results

At the 1,728 common timestamps on days 3–14, the strongest simple controls gave 0.1094 m at the northern end, 0.1240 m at the southern end and 0.0507 m for the level difference. Different controls won at each end.

Holding the head and borrowing a daily mean for the common level gave 0.1273, 0.1168 and 0.0507 m. Keeping the common level and borrowing the daily mean head gave 0.1146, 0.1454 and 0.0657 m. Neither passed all three limits.

Using both 25-hour means gave 0.1082, 0.1379 and 0.0657 m. The 72-hour averages missed by 0.1156, 0.1311 and 0.0562 m. One tidal day of relaxation produced 0.1156, 0.1310 and 0.0559 m.

## Physics

Head drives exchange. Getting one end closer does not assure the correct pressure difference. Both the sign and variation of the pressure forcing matter.

## Prediction

The result concerns a single retrospective boundary series from each sea. No method meets the joint criterion. There is no observation-based result for inner-strait circulation here.

## Decision

Use only the duration supported by the supplied boundary forecasts for now. Seek pressure, wind and upstream exchange guidance before attempting a longer run.

## Limitations

Only one eligible reference start. The model boundaries are regional proxies. This cannot validate navigation, internal exchange or local surge.

## Reproduction

Run head.py with the frozen December 31 station database and a new results path. The first array entry is north, the second south and the last the difference.

## Record history

- 2026-12-31 · Recorded the comparison, prior inputs and decision criteria before evaluating outcomes.
- 2026-12-31 · Closed the level and pressure trials. No extended assumption passed.

[Evidence and original files](https://tripofisch.com/sturgeon/lab-notebook/strait-pressure-memory-20261231.html#evidence) · [Record](https://tripofisch.com/sturgeon/lab-notebook/records/strait-pressure-memory-20261231.json)
