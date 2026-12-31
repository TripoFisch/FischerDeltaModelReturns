# How much does the sampling hour affect errors on days three through fourteen?

[Sturgeon lab notebook](https://tripofisch.com/sturgeon/lab-notebook/bay-hourly-verification-20261231.html) · Forecast verification · 2026-12-31 · running

Keep the extra hours of delivered forecasts apart from the official scores. Collect future measurements as they arrive.

## Question

Do issued forecasts have different apparent errors when every hour is included, especially in tidal rivers?

## Method

Freeze only delivered numerical station values from an issue with matching release records. Do not run the past forecast again.

Compare each complete six-hour block of measured errors with its last hourly sample. Keep each quantity, gauge, issue and model version separate.

Require equal reference runs and Delta clocks. Compare provisional USGS measurements provisionally and repeat excluding them. Omit readings with suspect or unrecognized quality flags. Exclude duplicate observation times and reject reuse of an observation within a forecast series.

## Measured

Receipt and target counts, full blocks, mean absolute error and root mean square error by forecast day.

## Results

Both variants of the 01:15 UTC issue had valid receipts at 02:24:41 UTC. The two models shared 59 Delta point mappings. The full watershed had 93 point mappings, which can include more than one quantity per site.

We recovered 36,480 additional hourly predictions directly from that publication, with an exact match on the previously retained values. No observations from forecast days three through fourteen were available at registration.

The 04:45 UTC issue reached the site at 06:37:35 UTC. We retained 22,320 and 14,160 extra hourly predictions from the two delivered versions with 93 station mappings. Their first complete day-three blocks still require later measurements.

## Physics

No change to hydraulic calculations.

## Prediction

The requested dates of the later measurements are still in the future.

## Decision

Keep results separate from published scores until measured evidence is available.

## Limitations

Forecasts share observations and weather across issues. Repeated errors are correlated. An interpolated prediction can lack the variability of an actual hourly simulation.

The first issue was archived after publication and before any target in this study. Future numerical results require later measurements. Only matching site and quantity records can enter each head-to-head comparison.

The routine sampler initially missed this second launch. Its ledger was recovered from both published files with the original publication log and matching file identities. The extra values were extracted from those files by 09:37:36 UTC. We omit any late last-reading baseline. No later forecast, measurement or simulation filled gaps.

## Reproduction

Run verify.py STORE ISSUE_RECORD CUTOFF, specifying an observed UTC epoch as cutoff. Repeat with --exclude-provisional. The issue record must have its own matching station ledger and public receipt.

The first verification snapshot uses a cutoff just after publication to confirm that hours still in the future receive no score.

## Record history

- 2026-12-31 · Registered the sampling comparison before the future targets were observed.
- 2026-12-31 · Sealed the first hourly issue and verified zero future results. Five scoring checks and five immutable storage checks passed.
- 2026-12-31 · Retained the second issue with recovery provenance. No subsequent measurements were read during extraction.

[Evidence and original files](https://tripofisch.com/sturgeon/lab-notebook/bay-hourly-verification-20261231.html#evidence) · [Record](https://tripofisch.com/sturgeon/lab-notebook/records/bay-hourly-verification-20261231.json)
