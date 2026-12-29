# Do the new gauge forecasts beat our earlier station method on identical readings?

[Sturgeon lab notebook](https://tripofisch.com/sturgeon/lab-notebook/front-cadence-legacy-20261229.html) · Bay and coastal interfaces · 2026-12-29 · completed

The recent salt correction improved the first five days compared with the older station forecast. By day fourteen the longer history won in both years.

## Question

How much of the apparent progress comes from changing the baseline or admitting different stations?

## Method

Compare the frozen forecasts against the public confidence-error-current and confirm-error-current summaries at the four first-of-month starts. Use only 2017 and 2018 derived rows on the declared date, site and band, minimum 80% measured target samples. Require exact sample counts, held reading and closing mean RMS to agree. Exclude mismatches and report causes before claiming agreement.

Use the existing normal, normalfull and four methods as controls. Compare both the broadest common direct tide and narrower older-background results at first five days, full fortnight, week two and day 14. Preserve losses against each reference separately. No new use of historical observations before the 15-day cutoff. Original controls may have access to longer prelaunch history and should be described as such.

Document the exact station and time support for the matched calendar, plus all omissions. Keep the previous archived model comparisons distinct from external competitors.

## Measured

Require gains beyond holding and beyond each existing calendar-control estimator for a recommendation. Do not interpret lack of direct competitor data as a win.

Stop on a digest, station, clock, unit or support mismatch. Preserve adverse changes, missing records and excluded gauges. Freeze controls and candidate formulas before looking at outcomes. No choice of a production method from these tests. There is no 2017–18 QUAL or Sturgeon hydraulic run available here. Keep all comparisons separate from the earlier 2026 conditional replays.

## Results

All 467 historical station and lead groups matched sample counts, errors from holding and errors from using the closing mean. The comparison used 112 station starts and 52,948 measured quarters for days 1–5, 117 starts and 153,846 quarters for fourteen days. Both week two and day fourteen had 119 supported starts.

The recent correction scored 170.36 µS/cm for the first five days. Earlier estimates with ordinary, detailed and stronger residual weighting scored 223.68, 208.36 and 245.91. Holding scored 299.44. Against the detailed method, 65 of 112 starts improved, with 45 losses above 5%.

Over fourteen days, the correction reached 210.42 against the older estimates of 225.64, 216.50 and 250.60. It beat the detailed estimate on only 56 of 117 starts and 60 losses exceeded 5%. Its 2018 average slightly worsened from 382.08 to 382.27. The direct seven-day and fourteen-day tides with interactions scored 223.37 and 216.64.

In week two the recent correction reached 229.65 against 206.83 for the older detailed estimate. On day fourteen it reached 255.47 against 196.29, including losses in both years. Holding reached 285.23 on day fourteen.

## Physics

The longer fit can separate more tidal frequencies and limits the departure from holding as residual variation increases. The recent correction puts greater emphasis on the current salt range. Both are local point estimates.

## Prediction

These are comparisons between station estimators at the same times. Neither a hydraulic model forecast nor a competing external model was available on these four calendar launches.

## Decision

Keep both methods as controls. Test a transition with lead time under a separate follow-up plan, recording that the differences between the methods are already known.

## Limitations

Older study summaries identify common observation counts and held error rather than individual raw time vectors. Their source hashes and published masks are required evidence. Longer training can legitimately improve their predictions.

The base is 17a83e937d5fdd7b732e168197863c0315de07a4. Only the 2017 and 2018 CDEC spring and late summer conductivity archives are in scope. Use the April 1 and September 1 issue clocks and the same archive 14 days earlier, March 18 and August 18. The two target intervals meet without overlap. Use a fixed eight-hour shift from local labels to UTC and test one hour earlier as a convention check. Forecast quarter hours 1 through 1344. No other field windows, 2022 or 2023 sensors, protected data, outside requests or solver runs. All later weeks were used in other studies. The earlier weeks may have supplied history there. Treat the eight as calendar transfers for this method, not untouched observations.

## Reproduction

Run quickcheck.py for the compact numerical audit, then use the linked replay guide for the complete computation. The input index records public sources and quality constraints. The guide distinguishes the commands that use public evidence alone.

## Record history

- 2026-12-29 · Registered hypotheses, calendar and acceptance rules before the calculation.
- 2026-12-29 · Keep both methods as controls. Test a transition with lead time under a separate follow-up plan, recording that the differences between the methods are already known.

[Evidence and original files](https://tripofisch.com/sturgeon/lab-notebook/front-cadence-legacy-20261229.html#evidence) · [Record](https://tripofisch.com/sturgeon/lab-notebook/records/front-cadence-legacy-20261229.json)
