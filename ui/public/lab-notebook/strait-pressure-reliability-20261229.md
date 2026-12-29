# Should a two-week tide rely less on distant weather?

[Sturgeon lab notebook](https://tripofisch.com/sturgeon/lab-notebook/strait-pressure-reliability-20261229.html) · Bay and coastal interfaces · 2026-12-29 · completed

Giving the forecast pressure less influence with time improved both weeks in a 25-start historical study.

## Question

If deterministic pressure is useful early and unreliable later, can the next week keep a smaller, safer contribution?

## Method

Keep both original and shifted pressure calendars and the unchanged 24-hour memory experiment. Use a single weight for all stations and launches. The first alternative damps the entire pressure departure from the measured 72-hour background with a seven-day e-folding time. Another linearly fades it to zero by the end of day 14. Both return toward the original tide with measured background as forecast uncertainty grows.

A physically different alternative expects the weather to return to earlier seasonal conditions. Gather NOAA air pressure at San Francisco from January 1 to December 28 of 2022 only. Require at least 75% of six-minute readings per calendar month, after rejecting flagged values. Fit one annual sine and cosine to twelve equally weighted monthly means. Fade the GEFS contribution toward this smooth seasonal pressure using the same seven-day e-folding time, preserving the earlier 72-hour mean pressure reference. The single earlier year is a prior, with no fitting to tide errors.

## Measured

Repeat the six-station, seven-station and independent-station calendar tests. Predeclare the primary comparison as the union of all 25 dates at independently available stations with four complete launches per year in every scoring band. The six-station overlap remains a sensitivity. Require both years to improve 14-day and week-two mean RMSE by at least 1% against the unchanged 56-line fit, no early or day-14 losses, no station or band worsening over 5%, and a whole-record gain when each launch is removed. Report both earlier calendars separately even when support is missing. Keep the original full-pressure correction in every panel. Reject a production change based on these already reviewed outcomes.

## Results

On the combined calendar, a seven-day decay reduced 14-day error from 7.98 to 7.35 cm across seven stations in 2023 and from 7.23 to 6.57 cm across six in 2024. The 2024 second week improved from 7.43 to 7.09 cm and day 14 from 7.88 to 7.65 cm.

Full pressure gave a smaller 2024 average of 6.36 cm but raised Richmond’s final-day error 9.97%. A linear decay gave 6.52 cm but failed on the shifted calendar. A seasonal pressure prior also breached the site limit.

Only three 2024 dates supplied input histories at all seven gauges. Keeping independent station calendars and a separate six-gauge comparison avoids treating the missing starts as successes.

## Physics

A deterministic pressure forecast becomes less reliable as lead time grows. A fixed decay is an approximation without a measured ensemble spread.

## Prediction

The seven-day weight passed the combined and shifted site tests. Both years had already been examined when this experiment was designed.

## Decision

Carry the seven-day weight into independent testing alongside the unmodified tide, full pressure and linear alternatives. Leave the operational model unchanged.

## Limitations

Weighting the control forecast by a fixed horizon approximates growing atmospheric uncertainty. A single 2022 pressure record cannot establish climate. The historical pressure field is one weather forecast, and all model decisions here need later validation.

Historical measurements can have been revised. First receipt is unverified. No deployment.

## Reproduction

Use the supplementary replay guide with the original station, terrain and forecast receipts. Check paired support and timing in the registered plan before reading the reported comparisons.

## Record history

- 2026-12-29 · Registered hypotheses, calendar and acceptance rules before the calculation.
- 2026-12-29 · Carry the seven-day weight into independent testing alongside the unmodified tide, full pressure and linear alternatives. Leave the operational model unchanged.

[Evidence and original files](https://tripofisch.com/sturgeon/lab-notebook/strait-pressure-reliability-20261229.html#evidence) · [Record](https://tripofisch.com/sturgeon/lab-notebook/records/strait-pressure-reliability-20261229.json)
