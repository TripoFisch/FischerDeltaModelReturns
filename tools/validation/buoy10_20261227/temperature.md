# Does estuary temperature explain fishing rates a calendar misses?

Registered on 27 December 2026 UTC against
ef376c39577853bb8c33d691f632f17e6943a254. Keep the same Washington
Chinook dates, effort, exclusions, training years and two test groups
as [the fixed week experiment](weeks.md). The station inventory indicates
a possible gap in 2024. Report it explicitly. Keep 2026 reserved. Score
Chinook alone because the model has no local coho thermal curve.

Use [NOAA station 9439040](https://tidesandcurrents.noaa.gov/stationhome.html?id=9439040)
at Astoria. Take the mean of at least 18 valid hourly Celsius readings
per local calendar day. Reject missing or flagged readings. Predict for
each lead 1–14 using one water temperature day ending at least 48 hours
before local midnight at forecast origin (target day minus lead minus
three calendar days). Never use weather observed after origin. These are
historical measurements downloaded today. Past bulletin delivery times
and revisions are unknown. This is a delayed-observation screen only.

Test the existing three adult fall Chinook thermal bands in fishing.toml.
For each lead separately, fit the overall training count per unit of
effort times thermal score, with denominator equal to the sum of effort
times thermal score. Multiply that scale by the applicable thermal score
at prediction time. Repeat within each fixed week to ask if temperature
adds information to calendar timing. Compare the first model to a flat
August rate, and the second to training-week rates, both using the same
supported dates. No tuning of thresholds, scale with future effort,
other drivers or lag search. Report missing dates rather than filling
them. Report the temperature band distribution, with any uniform bands
clearly identified.

Require at least 30 supported training days per lead and five per week,
20 supported test days per split per lead and two test years per split.
Evaluate all 14 leads separately. Also report pooled effort-weighted RMSE
in days 1, 2–5, 6–10 and 11–14. A candidate advances only if supported
at all leads and at least 5% better than its calendar control in all
four bands on both later groups without a lead more than 5% worse.
Stop even on failure. No claim about hunger, catch probability, future
access, other species, fish numbers or causation. The station is one
part of an estuary, with unknown overlap with individual fishing sites.
