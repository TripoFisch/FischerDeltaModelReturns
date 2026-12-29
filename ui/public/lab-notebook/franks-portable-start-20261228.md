# Does the stored-water correction survive the unmodified transport solver?

[Sturgeon lab notebook](https://tripofisch.com/sturgeon/lab-notebook/franks-portable-start-20261228.html) · Delta salinity · 2026-12-28 · completed

The portable one-pool calculation matched the instrumented results. Half a tidal day gave the same pass pattern.

## Question

Can a portable prior-tide restart reproduce the mixed-store gain without instrumenting the transport solver? Does the choice of one or two tides control the result?

## Method

Use the tagged 2.1.3 Python transport and native water, no probe, limiter or partition hooks. Reproduce the mixed western control and the prior 25 hours of signed storage correction independently on each of the six existing dates. Pass only the selected pool, available channel updates and water history through issue. Add a 12.5-hour transport sensitivity using exactly the same 25-hour gauge estimates. Keep the other independent regional restarts outside this paired component test. No new geometry, parameters, gauge sources or observation windows.

## Measured

Demand simulation agreement within 1e-5 at all 43 gauges with the earlier western and mixed-history arms, identical timestamps and water hashes, nonnegative tracer, mass accounting and unchanged prior-tide selection rules. Report both lengths against the western baseline at full length and in week two. Check both target sites on five of six starts including August across RMSE, MAE and late RMSE and protect all eligible full-period records from over 5% loss. Suppress any inference of robust improvement if the shorter history reverses those conclusions. Unit-test zero increments, opposite signs, future-data exclusion, invalid volumes and unsupported boundaries. This tests local research readiness only.

## Results

The released transport solver reproduced all six controls exactly. The 25-hour trial matched within 5 × 10^-13 µS/cm across all 43 sites. A repeat after formatting reproduced all 18 saved prediction files and their 18 run receipts byte for byte.

Both lengths improved Bacon on six starts and Holland on five under the three-part rule. Network budget errors stayed below 5 × 10^-8. No eligible gauge lost over 5% on full-period RMSE.

Bacon improved on all five supported last days. At Holland the November 19 last-day error rose from 43.61 to 43.64. That run ended four hours short.

## Physics

The restart transfers the estimated concentration difference through observed channel corrections and simulated signed flows. No internal transport patch or regional constant is required.

## Prediction

Across the six historical starts, 94 of 231 eligible comparisons beat holding, up from 92. At eight gauges excluded from the corrections, 23 of 48 beat holding in both runs.

## Decision

Retain pool_start.py locally for a new as-issued test with the full regional configuration. No default or website change.

## Limitations

Use the previously frozen six starts, 2.1.3 commit d4fb95ab and regional dsm2.toml 9850a61d. The same known intervals and mixed-provenance forcing cannot validate an issued forecast. No DSM2 conductivity comparison, protected holdout, live switch or automatic update.

Requires a supported mixed pool. The two histories use the same 25-hour gauge estimates. Both use known dates and cannot certify an issued forecast.

## Reproduction

Follow reproduce.md in tools/validation/bay_franks_20261228. The receipts link the previous inputs, archived outputs and exact solver version.

## Record history

- 2026-12-28 · Registered before examining new results.
- 2026-12-28 · Completed locally on the research server after 2.1.3. Retain pool_start.py locally for a new as-issued test with the full regional configuration. No default or website change.

[Evidence and original files](https://tripofisch.com/sturgeon/lab-notebook/franks-portable-start-20261228.html#evidence) · [Record](https://tripofisch.com/sturgeon/lab-notebook/records/franks-portable-start-20261228.json)
