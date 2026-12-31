# Does rounding near zero hide the crossing time between tide gauges?

[Sturgeon lab notebook](https://tripofisch.com/sturgeon/lab-notebook/watershed-delta-tide-clock-20261231.html) · Tide transfer, operational timing and station clocks · 2026-12-31 · completed

The tide at Amorco Pier peaked 5.55 minutes after Martinez on average. A signed timing estimate reduced Martinez RMS 2.4%, but the same correction lost at other gauges.

## Question

Does a signed sub-interval lag explain the apparent drag benefit at Martinez? Does it also help when the gauge and its tide reference occupy the same site?

## Method

Inspect the existing Rust peak finder and Python boundary wrapper. Test exact signed delays from minus twelve through plus twelve minutes on known daily and twice-daily waves sampled every quarter hour. Verify reference-level invariance, flat inputs, short records, opposite directions and missing coverage. Preserve the current seven-day fractional lag and 24-hour join as the control.

Primary arm. On one common earlier interval, compute correlations for all signed integer shifts from minus eight through eight quarter-hours. Fit a parabola around the best interior value including zero. Use the same gain, offset, shift interpolation and current-level join as the control. Second arm. Use the same signed fit on paired six-hour level differences to suppress slow weather offsets. Third arm. Apply the signed level fit only when the source observation and requested astronomical tide are from distinct identified stations. Exact same-site pairs retain the existing fit under that last rule. No place-name switches or fitted constants.

Keep the earlier 2024 and 2026 studies as development diagnostics only. Seal a fresh noon issue on the first of each month of 2023 at Martinez, Port Chicago, Richmond and San Francisco. Keep the earlier tide-panel coverage, datum, flag, stuck-value, input and verification rules. Each candidate uses only the previous seven days and known astronomy. Require 80 percent support, finite matched cutoff and enough common earlier pairs. Retain control on weak or failed fits. Acquire verification only after all eligible forecasts are sealed.

Compare CDEC Martinez water level with independently sampled six-minute NOAA 9415102 water level during the 2023 windows, on common observed half hours only. Do not align clocks to minimize error. Measure M2 timing difference, signed level-change agreement and distance separately. Contrast UTC windows in Pacific daylight and standard time. Check recorded site coordinates and whether a large time-zone step is credible. Treat missing records and preliminary observations as unsupported. Do not use the extra observations to issue the forecasts.

Report exact paired 14-day and first-day level RMS, centred RMS and mean absolute M2 timing and amplitude errors. Require at least nine complete starts per gauge. The global arms require a Martinez majority improving total and centred error, lower means on both at Martinez and at least two companions, no more than five percent first-day harm and no timing loss at Martinez. The distinct-station arm requires the same Martinez checks plus identical outcomes at all colocated sites and a second independent displaced-site comparison before any broader use. No forecast promotion on these historical data.

For independent displacement, transfer NOAA 9414290 San Francisco astronomy to NOAA 9414750 Alameda measured levels using identical 2023 cutoffs and the same signed, differenced and distinct-reference rules. This intentionally displaced experiment does not replace Alameda’s own local tide. Require nine complete starts, mean and majority gains on both total and centred error, and no first-day or timing loss before advancing the distinct-reference proposal. The two Martinez inputs are CDEC MRZ observations and NOAA 9415102 predictions. The other three reference pairs are colocated.

## Measured

Synthetic angular and signed lag errors, station clock evidence, independent level comparisons, recovery of previously lost sub-step timing and paired forecasts.

## Results

Across all 25 known synthetic delays the largest timing miss fell from seven minutes to 0.011 with the signed search and 0.014 with earlier level differences. These are numerical tests.

Across 7,980 real half-hour pairs, the observed lunar tide at Amorco arrived 4.90 to 5.99 minutes later than Martinez. Its average was 5.55 minutes, with 5.34 in standard time, 5.74 in daylight time and 5.18 during transition windows. This argues against a one-hour clock shift.

The 2023 holdout supported 59 of 60 forecasts and 58 verification windows. At Martinez, signed fitting lowered mean RMS from 10.009 to 9.764 cm and mean absolute M2 timing error from 5.845 to 3.618 minutes. The difference method achieved 9.794 cm and 3.737 minutes. Total and mean-removed error both improved in seven and ten starts respectively.

Both methods increased error at all three colocated gauges. Restricting the rule to displaced stations kept every colocated issued array identical but slightly worsened the independent Alameda transfer from 9.782 to 9.793 cm. No candidate passed.

An initial comparison of derived harmonic aggregates flagged rounding differences. An independent check confirmed 35 identical raw colocated forecasts. The main decision stands.

## Physics

A tidal wave travels between locations. A real delay may be shorter than half the time between observations. Separate one-sided lag searches cannot refine a zero-lag endpoint. Contrasting the same clock at two sites and a colocated prediction helps distinguish travel time from a sampling artifact.

## Prediction

Recover known simulated lags of either sign below half the reporting interval. If a displaced boundary explains the empirical rate result, the signed fit should help there more than at colocated references. Measured phase differences can include genuine hydrodynamics, filtering, time rounding and gauge errors.

## Decision

Keep the ordinary boundary. The timing difference is observable, but a universal signed fit and an all-displaced-site rule both failed transfer. Test whether a narrow correction at the actual zero-lag endpoint avoids disturbing sites where a delay is already resolved.

## Limitations

Gauge separation alone cannot identify travel time. Station hardware and datum differences limit what can be inferred. Retrospective station access differs from actual delivery before a live issue.

## Reproduction

Use an isolated research process. Retain all controls and clocks. Seal the independent issues before requesting 2023 verification.

## Record history

- 2026-12-31 · Registered the synthetic timing test, two signed search methods, a distinct-station check and 2023 paired observations before fitting or collecting those records.
- 2026-12-31 · Added the geographically distinct Alameda transfer before retrieval and fitting. NOAA’s documented San Francisco station problem affected January through July 2024. The prior study excluded those starts. Its August lookback begins after replacement data were validated on 24 July.
- 2026-12-31 · Locked the 2023 predictions before verification, retained the preliminary flags and complete paired readings, then audited equal arrays after a rounding difference in derived terms. No operational change.

[Evidence and original files](https://tripofisch.com/sturgeon/lab-notebook/watershed-delta-tide-clock-20261231.html#evidence) · [Record](https://tripofisch.com/sturgeon/lab-notebook/records/watershed-delta-tide-clock-20261231.json)
