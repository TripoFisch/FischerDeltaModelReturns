# Can six-hour forecasts recover the timing of a tide?

[Sturgeon lab notebook](https://tripofisch.com/sturgeon/lab-notebook/delta-sparse-tide-20261231.html) · Forecast verification · 2026-12-31 · completed

A smaller tidal swing improved Rio Vista and hurt Grant Line Canal. The method that best recovered a proposed change to tidal timing often missed the actual readings by more.

## Question

Can changes in conductivity timing that helped on the first two days survive the much coarser late forecast clock?

## Method

Estimate tidal strength and timing with a moving week, the whole forecast or a local smoothing rule. Use one issued Sturgeon forecast at a time and earlier channel sections. Keep each four-point daily mean and prohibit negative concentrations.

Check the proposed change against the earlier hourly method at the same four times on each of the first two days. Compare the three alternatives with the original measurements, DSM2 and holding the last confirmed reading.

Leave incomplete forecasts unchanged in the main test. In a separate follow-up use their first thirteen complete days and keep day fourteen unchanged.

## Measured

All 56,418 salt comparisons from the December 31 paired report. The 24 forecasts started on 14 dates. Each focus station had 81 comparisons and 59 distinct readings on day fourteen.

Root mean square error in µS/cm at 23 conductivity stations. Two salinity stations were scored separately in PSU.

## Results

Only 16 forecasts had a complete six-hour clock, below the required 20. The seven-day fit recovered more of the assumed early response at Rio Vista than smoothing did.

At Rio Vista on day fourteen, smoothing cut error from 215.41 to 192.96 against 211.70 for DSM2. The seven-day fit increased error to 219.46. On the 66 comparisons with confirmed starting readings, holding gave 116.95 and smoothing gave 197.74.

At Grant Line on day fourteen, a two-week fit cut error from 135.18 to 134.85. DSM2 was closer at 133.63. Smoothing increased error to 135.26.

Across all days the smoothed alternative beat DSM2 at 11 of 23 conductivity sites, up from seven. It still beat holding at only six. The separate thirteen-day check raised the DSM2 count to 12 but failed again at Grant Line.

## Physics

A weak or misaligned tide at six-hour intervals has several possible explanations. Retaining hourly model values through day fourteen would distinguish wave damping from missed peaks.

## Prediction

Rio Vista improved against DSM2 with smoothing but stayed behind the last reading. Grant Line missed the required DSM2 threshold in both tests.

## Decision

Keep the forecasts unchanged. Test transport and salt balance with hourly diagnostics throughout a new fortnight before trying a station correction.

## Limitations

The tests reuse overlapping forecasts. Early hours receive more weight because forecasts were stored more often. These are historical measurements of the tested forecasts.

The timing reference is itself a proposed change. Two opposite twelve-hour waves can agree exactly every six hours. Preserving an average concentration does not establish conservation of salt.

Eight launches from December 3 through 8 entered the sensitivity test only after the main test failed. We could not verify the geometry assignment at two other stations.

## Reproduction

Use the frozen Delta archive and follow the strict and supplemental commands in the study README. The six synthetic tests also run without the archive.

## Record history

- 2026-12-31 · 09:58 UTC · Registered the three sparse-clock operators and decision rules. SHA-256 8c415ec9dfbb50493183a859308ad134b7b69d53183931465eb8d6315cc0af4b.
- 2026-12-31 · 10:02 UTC · Added a thirteen-day sensitivity check after the original 56-point test missed its minimum support. SHA-256 3bb18e20feb660c3573d30b409024d162560df38cc758d43ac42fa8edda77cf5.
- 2026-12-31 · Keep the forecasts unchanged. Test transport and salt balance with hourly diagnostics throughout a new fortnight before trying a station correction.

[Evidence and original files](https://tripofisch.com/sturgeon/lab-notebook/delta-sparse-tide-20261231.html#evidence) · [Record](https://tripofisch.com/sturgeon/lab-notebook/records/delta-sparse-tide-20261231.json)
