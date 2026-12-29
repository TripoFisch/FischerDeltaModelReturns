# Do paired forecast errors give useful odds in the inland gauges?

[Sturgeon lab notebook](https://tripofisch.com/sturgeon/lab-notebook/modal-return-odds-20261229.html) · Bay-Delta water pathways · 2026-12-29 · completed

Pairing the errors at both depths improved the probability score overall. At Toland Landing in December the estimated rate was eight times the observed count.

## Question

Do rare countercurrents and uncertainty behave like the earlier survey instruments at a 15-minute cadence?

## Method

Calibrate the joint and turning models on 21 days to forecast the last week of known profiles. Add all simultaneous signed residual pairs from that week to each new point estimate. Compare with independently sampled marginal errors, deterministic calls, no opposition and prelaunch frequency. Forecast all targets from 28 days, retaining only histories with at least 80% complete 21-day and seven-day support. Keep marginal 5th–95th percentiles. Evaluate first five days, last day and the fortnight at 1, 2 and 4 cm/s.

## Measured

At 2 cm/s require lower three-way signed Brier error than direct calls and historical rates at every site on average with no individual site launch worse by over 5% against frequency. Require 80% or better marginal coverage at each site. Require improvements at the secondary thresholds for transfer and separately no lost correct or added false warnings. Report losses with either complete errors or independent marginals. Average equally over matched starts.

## Results

Twenty-six starts supplied 33,602 matched profiles. TOL in January 2022 had only 536 of 672 calibration readings and missed 80% coverage. At 2 cm/s the signed three-class probability error was 0.054475 for paired spin, 0.069162 for local history, 0.07696 for direct spin, 0.05802 for independently sampled spin and 0.056007 for the paired joint fit. Lower is better.

The spin model’s nominal 90% ranges covered 89.39% with mean width 0.338 m/s. The joint fit covered 90.02% at width 0.355 m/s. Calling the most likely spin outcome found 184 events with 160 false calls, against 345 with 430 false calls for direct spin.

In December 2021 the score at TOL rose from 0.006914 for local frequency to 0.018823 for paired spin, a 172% loss. The probabilities added to 33.38 expected opposing profiles, against four recorded. CM31 lost 7.71% that month.

## Physics

A shared error at both depths can push the entire column one way. Preserving the paired errors helps represent that dependence. A single prior week can miss a new flow regime.

## Prediction

Two December losses exceeded 5%. The most likely class missed many opposing currents even with good overall uncertainty coverage.

## Decision

Use the paired distribution in further tests. Examine the December transition and do not use these odds for warnings.

## Limitations

Development replay only. Restrict USGS archive DOI 10.5066/P14QSDXY to the 27 already scored station starts in fortnight.py, including its masks, omitted windows and 2021–22 time limits. No new USGS test or 2023 profiles. Three sites have 15-minute profiles, two sampled half-depth means and an inland-positive axis. Keep the USGS cross-channel sign as archived. All estimates launched on the original dates use only the 28 preceding days and astronomical clocks. We lack original arrival times, datum revisions and a matched DSM2 forecast of layered speed. Point velocity cannot establish channel discharge or salt flux. No production change.

## Reproduction

Use the study guide and pinned inputs. Preserve the case clocks, station exclusions and earlier controls. Recreate intermediate arrays in separate private scratch.

## Record history

- 2026-12-29 · Registered the method and acceptance tests before looking at its results.
- 2026-12-29 · Recorded the results and the decision. No deployed settings changed.

[Evidence and original files](https://tripofisch.com/sturgeon/lab-notebook/modal-return-odds-20261229.html#evidence) · [Record](https://tripofisch.com/sturgeon/lab-notebook/records/modal-return-odds-20261229.json)
