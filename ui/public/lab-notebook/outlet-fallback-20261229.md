# How does the ensemble compare with Sturgeon’s seven-day fallback?

[Sturgeon lab notebook](https://tripofisch.com/sturgeon/lab-notebook/outlet-fallback-20261229.html) · Bay and coastal interfaces · 2026-12-29 · completed

The ensemble beat the Bay runner’s seven-day fallback on pooled daily differences, yet lost on non-overlapping launches and in 2021. Keep the current fallback.

## Question

Holding yesterday’s DTO value is a useful control, while the Bay runner can instead carry a seven-day mean into the extension. Which gives a better freshwater input after the first two days?

## Method

Use the exact earlier 895 simulated launch times, lag assumptions and signed forecasts. Keep January 2021, January 2023 and previous gap exclusions fixed. Verify input and solver hashes. Reproduce the earlier signed results before comparison. Supply the Bay runner only pre-cutoff daily DTO as its daily retrieval. Close off network and wind input and present a nominal 48-hour source ending at launch plus 47 hours. Call extension_hours unmodified. Intercept the precise freshwater vector at the start of the fit, before any field reconstruction or file access. No network correction or forecast vintage is synthesized.

Require every sampled hour from the start of day three through the end of day fourteen, plus the single previous joining hour, to agree with the independently calculated trailing seven-day input to 10⁻⁹ m³/s. If the unaltered runner cannot be used, preserve the failed comparison. No substitute implementation. Retain the documentation distinction between an unavailable network and the available network’s separate variation.

Compare the native weekly fallback with last eligible DTO and the already frozen ensemble, without learning any new parameters. Score daily leads three through fourteen pooled and individually and report the average discharge over that window. Include two additional delays, each year, actual non-overlapping starts and the provisional four-station proxy on exactly the complete fourteen-day windows of the original simulation. Do not use an observed target to fill the first two days.

## Measured

Require lower pooled RMS and mean absolute error against Dayflow than both controls at the central reporting lag, lower RMS on disjoint launches against both, and no calendar or delay RMS degradation above two percent against the better control. Require no more than five percent degradation on the auxiliary provisional 2024 proxy for the primary two-day delay. Count ties and wins against the runner fallback. If any comparison fails, do not select a replacement.

## Results

Every one of 775,965 captured values over 2,685 runner calls agreed with the seven-day input mean through the joining hour and every hour of days three to fourteen. No network or wind input was supplied.

At the two-day additional reporting delay, Dayflow RMS over days three through fourteen was 573.13 m³/s for the runner fallback, 545.73 for the latest eligible value and 538.53 for the frozen ensemble. The ensemble improved 2023 from 794.9 to 731.6 and 2024 from 511.9 to 487.0 relative to the fallback.

Across disjoint launches the runner’s mean was better, 490.2 versus 556.4 m³/s. In 2021 it scored 282.6 versus 297.2. The provisional proxy also favoured the weekly mean on 30 overlapping starts, 358.01 versus 368.90.

## Physics

The experiment isolates the fallback argument to the extension fit. Network-driven changes, tidal structure and the joining offset are outside the captured quantity.

## Prediction

The frozen ensemble failed the annual and disjoint requirements. No claim about complete operational forecasts or a competing model follows.

## Decision

Reject a fallback replacement. Keep the seven-day reference in any later water-level or transport experiment.

## Limitations

This checks the driver vector of one fallback branch. A runner using the network can superimpose separately forecast exchange on this value. No complete forecast or network publication was evaluated. Neither daily series has archived first-release times.

A physical model test cannot authorize an operational change. No deployment.

## Reproduction

Run quickcheck.py for the compact numerical audit, then use the linked replay guide for the complete computation. The input index distinguishes historical publications, station files and code identities.

## Record history

- 2026-12-29 · Registered hypotheses, calendar and acceptance rules before the calculation.
- 2026-12-29 · Reject a fallback replacement. Keep the seven-day reference in any later water-level or transport experiment.

[Evidence and original files](https://tripofisch.com/sturgeon/lab-notebook/outlet-fallback-20261229.html#evidence) · [Record](https://tripofisch.com/sturgeon/lab-notebook/records/outlet-fallback-20261229.json)
