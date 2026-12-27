# Can we save a genuine two-week Morgan City outlook before the first target?

Registered December 27 UTC on `280a3d8a70ca86bfc3253cc2f10c9665e46719f2`. The
[initial-condition trial](initial.md) missed its summer requirement.
No change to public forecasts or advice is justified. This new
experiment tests whether the inputs actually arrive together and,
if they do, preserves one forward winter example without any
observations from its target period. It cannot validate summer.

## Cutoffs before the first full day

Freeze 12 UTC December 27, 2026 as the input time. Save actual retrieval
and preparation times separately. This is not a claim of issuance at
12 UTC. Require every input and the completed predictions to be
available before 00 UTC December 28. Target the next 14 full UTC
dates, December 28 through January 10 inclusive. Use [the same
USGS sensor](protocol.md). Request only December 23 through 12 UTC
December 27. Keep timestamp, location, version, flag and unit checks.
Screen 72 hours of readings ending two and six hours before the
input time separately. Exclude any reading whose current version
is timestamped after the input time. Require at least 58 qualified
hours, a final reading no more than two hours before cutoff and an
available value 24 hours before that reading for each delay.

If either fails, archive the failed screen and stop before weather
or predictions. Do not use older inputs, adjust the dates or silently
switch to one delay. A published gauge report is insufficient without
on-time water in the capture.

## Only if water arrives

Use the December 27 00 UTC NOAA GEFS control for 2 m temperature.
Extend the [source checks](weather.md) to hours 6 through 360 at
six-hour intervals. Require all fields at or before the input time.
Keep the same Franklin normals. If the needed issue or late leads
are absent, report that absence. No substitution or extrapolation.

Freeze the [earlier coefficients](initial.json) for Q4, the quarter
of origin. Begin from the same recent anomaly. Integrate the
[heat response](heating.md) from input time through the twelve-hour
gap and the next 14 dates. Compute the mean over each full target
date. Apply the frozen holding and daily-change fractions by labelled
day, without refitting for the extra twelve hours. Compare with
holding, the fixed-memory control with age through each target noon,
the unadjusted heat calculation, and the corrected calculation with
no forecast air departure. Report the gap and actual leads from
preparation. Store all inputs, versions, run receipts, predictions
and checksums before the first target. No observations from later
than 12 UTC December 27 in any input.

## Future verification

Do not inspect or score the target dates before January 12, 2027
00 UTC, after these overnight tasks end. No background task or live
system change is authorized by this study. If predictions exist,
compare all methods to the same exact daily USGS means with at
least 20 eligible hours per target day. Require all dates. Show
signed error by day, RMSE and category errors on days 1–3, 4–7
and 8–14. On both delays require at least 5% lower RMSE than
holding in week two and overall, no band more than 5% worse than
holding or unadjusted heat and no extra category errors overall
versus holding. Report every loss and missing observation. At most
recommend a larger prospective evaluation. No external competitor
is established at this location. No catch inference.
