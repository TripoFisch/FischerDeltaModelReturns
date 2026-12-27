# Does forecast air temperature bring us closer to the lagoon measurements?

27 December 2026 UTC at `22d54cfc9ffc6381be1101120cd405f5f053aca3`. After the
[availability test](weather.md) and before computing errors, freeze
one weather adjustment. Use the 14 dates and 125 site measurements
in [the weather audit](weather.json). All 14 forecasts of each date
are for exactly the same sample. The previous spatial study and
overall coverage are known. The comparison is a research replay
of a water input. No Sturgeon forecast of these temperatures was
issued. The NOAA weather predictions were issued. No 2026 data.

Use the [registered shallow sample](pairs.md) and 2018–22 only
to fit one annual water cycle at each of the 30 supported stations.
Regress observed °C on a constant, sine and cosine of the annual
and semiannual cycles, one vote per site date. Phase is fraction
of the calendar year since January 1. Require rank five. Do not use
2023 or later measurements for fitting. For each forecast cutoff
hold the most recent reading at the same site in an annual file
recorded as modified by then. Require an earlier observation date.
Report the age of this deliberately stale baseline. A direct,
independently issued water comparison is unverified.

Test a simple response of the shallow lagoon surface to upcoming
weather. Use 75% of the seasonal water estimate and 25% of the mean
of the four forecast air temperatures for that survey date. This is
a fixed sensitivity, not a fitted heat budget. Do not use later
weather issues or estimated survey times for the earlier predictions.
Compare the sampled reading, not a daily mean. Flag any estimate
outside −2 to 40 °C and stop on a missing control or rank failure.

Score each lead, days 1–3, 4–7, 8–14, both years and the four
quarters. For all three methods report RMSE, bias, empirical signed
10th and 90th percentiles and wrong seabass and seabream temperature
ratings using the model bands. Check both pooled measurements and
equal survey-date weighting for RMSE. Do not count the same actual
observations on different leads as independent. Require each band
to improve RMSE by 5% against both controls under both weightings,
no increase in rating misses, improvements in both years by band
and no individual lead or quarter more than 5% worse. Passing would
justify a separate study only. Do not change live settings.
