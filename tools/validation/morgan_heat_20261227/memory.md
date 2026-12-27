# Does local river memory predict temperature on complete April–December starts?

December 27, 2026 UTC on `280a3d8a70ca86bfc3253cc2f10c9665e46719f2`.
The [year-round source check](protocol.md) failed first-quarter
coverage. Register the narrower question before computing any errors.
The [archived clocks](support.json) give 25 eligible starts from
April 8 to December 8, 2026. Retain them all, without changing dates,
observation cutoffs, approval filters or daily support. A successful
restricted trial would justify independent future testing only. No
full-year claim. No issued Sturgeon temperature or comparable NOAA
temperature series has been verified at this point. Holding is a
separate control.

## Before predicting

Use [USGS 07381600](temperatures.json) on the Lower Atchafalaya.
Train once on 2015–21, the seven years with over 80% coverage in
versions known by January 1, 2026. For each calendar day average all
qualified daily means within 15 calendar days on either side, wrapping
at New Year. Average separately by year, then across years. Treat
February 29 as February 28. Require 20 exact hours for a daily value,
15 contributing dates for a year and at least five contributing years.

Use the same available 72-hour history as in the screen at two and six
hours' assumed reporting delay. Exclude modified readings if the saved
version postdates the issue. Use only readings at or before cutoff.
For each available history hour subtract the seasonal daily mean
for its UTC date. Average these departures.

* Hold the last available reading. Compare this separately from
  using the seasonal daily mean with no adjustment.
* For **fixed memory** add the average departure to the target
  seasonal mean, multiplied by exp(−elapsed days / 14). Measure age
  from the last available reading to noon on the target UTC day.
* For **fitted memory** estimate a separate persistence fraction
  for each delay, calendar quarter of the start and day ahead.
  Fit by least squares through zero, constrained to [0, 1], from
  the average recent departure to the target daily departure.
  Within the earlier archive take daily starts from January 5
  through December 17 inclusive so all histories and targets stay
  in their training year. For this estimation only, calculate each
  training year's departures using the other training years.
  Require 100 pairs and five distinct years per fraction. Earlier
  examples are calibration data available by January 1, 2026.
  They do not demonstrate historical forecast skill in those years.

## Evaluation and decision

Predict the following 14 full UTC days including the date beginning
at 00 UTC on the start. Only after fixing all estimates compare
with measured daily averages, using the 20-hour rule. Give RMSE
in °C, signed bias, middle 80% of errors, distinct days, per-start
spread and the count of incorrect [red drum temperature categories](../../../regions/mississippi-atchafalaya/fishing.toml)
(below 12, 12 to below 28, 28 or above). Report warm and cold
misclassifications separately. This tests a threshold at one sensor,
never red drum presence. Use day-by-day results, days 1–3, 4–7,
8–14 and each quarter. Report overlapping dates explicitly.

Require all 25 starts and both delays, no missing method on an
accepted target and no retuning. For each memory model require
5% lower RMSE than both holding and the calendar in each lead band,
no lead or quarter-band regression over 5% against holding, no more
category errors per band than holding, and a narrower middle 80%
of errors in week two than holding. Fitted memory must also beat
fixed memory by 5% in all three bands and have no more category
errors than fixed in each. Report individual failures. Do not
change the production model or impute salinity from temperature.
