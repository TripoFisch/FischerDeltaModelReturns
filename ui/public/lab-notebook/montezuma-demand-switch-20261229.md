# Test the stage cutoff across multiple irrigation locations

[Sturgeon lab notebook](https://tripofisch.com/sturgeon/lab-notebook/montezuma-demand-switch-20261229.html) · Suisun Marsh · 2026-12-29 · completed

Letting a fraction of total demand run between the two existing water-level limits cut Tom Paine’s conductivity error by 28%. It also made September’s last day worse, so the original settings stay in place.

## Question

Do two local levels or a distributed rule better represent the drawdown and avoid a distant numerical switch?

## Method

Require exact reproduction of original commands before trying a lower published cutoff, separate levels and two continuous alternatives. Evaluate seasonal drawdown, EC and sensitivity to tiny hydraulic changes.

## Measured

Stage at the upstream end, discharge, withdrawals, regional conductivity, timing, rival and held-reading benchmarks on their actual supports.

## Results

The original control reproduced every five-minute command for six issues. The lower 1.0 and 1.3 ft limits caused a dry reach at step 11 in August and increased October 3 water-level error. Applying the original on and off levels separately at the two pump nodes raised mean local conductivity error from 472.18 to 535.55 µS/cm over five measured issues.

With the common linear fraction, local error fell to 338.67 µS/cm. Independent fractions at the two nodes gave 342.50. The common treatment changed the August 19 score from 821.71 to 296.47, September 3 from 331.90 to 196.47 and October 3 from 210.63 to 203.77. August still lost to holding the last reading at 213.94 µS/cm. October 18 and November 2 had no control change. The original November 19 package lacked a Tom Paine conductivity score.

August delivery changed from about 865,542 to 874,898 m³ while the original 2,202 on and off transitions disappeared. The two pilot water-level errors averaged 1.9323 ft at TPP originally and 1.9264 ft with the common fraction. Removing the mean reduced these to 0.8101 and 0.7888 ft. The raw August error alone rose from 1.3842 to 1.4369 ft.

Over 233 regional comparisons the original, common and separate fractional errors averaged 433.93, 431.07 and 431.15 µS/cm. The common option improved 70 pairs, tied 83 and worsened 80. It kept 96 wins in 231 comparisons to holding steady and 14 of 21 against DSM2 QUAL. The matched errors were 853.07 against 859.41 µS/cm. Tom Paine itself has no direct DSM2 comparison.

The common option passed the broad flow check. The sole loss over 5% was the fourteenth day of September 3 at Tom Paine, 222.27 to 246.10 µS/cm. The separate fraction also lost 10.84% there. A branch-order challenge under the original solver showed a 6.16 µS/cm remote difference. The numerical and physical follow-ups retain those failures.

## Physics

Many small withdrawals need not share a single switch. Reducing rapid switching while preserving nearly the same total volume changed conductivity substantially. Pump operation and cutoff distributions remain unmeasured. Absolute stage errors are still large.

## Prediction

The regional and local averages improved without an additional win against persistence or DSM2. One lead-specific loss and the unresolved pressure and numerical checks block a recommendation.

## Decision

Reject the lower cutoffs and independent abrupt switches. Keep the two continuous responses in research. Check the September exception, actual measurement location, hysteresis and numerical stability before any operational choice.

## Limitations

The river measurements do not identify true pump activity. These are diagnostic alternatives on known historical windows.

## Reproduction

Run tp_demand_clock.py for the extended November clock, then tp_demand.py screen. Use tp_safeguard.py with tp_demand CASE ARM for dref, dlower, dnodes, dfraction and dcommon on the pilots. Run dnodes and both fractional cases for September 3 and November 19. Use tp_response.py on the matching dates and tp_benchmark.py tp-demand dnodes dcommon dfraction for the common regional comparison. The separate demand-motion study supplies the location and ordering controls.

## Record history

- 2026-12-29 · Registered before inspecting the new numerical results.
- 2026-12-29 · Before changing any dynamics, the clock assertion found that November 19 uses a 172 h prelaunch period and a 332 h verification period. Read the original extra 48 five-minute inputs and verify the other 6,000 samples exactly. The other five starts have 168 h prelaunch and 336 h verification. No timestamp shift.
- 2026-12-29 · Completed all scheduled controls and regional comparisons. The common continuous activation improved averages but failed the September day-14 veto and the strict numerical challenge.

[Evidence and original files](https://tripofisch.com/sturgeon/lab-notebook/montezuma-demand-switch-20261229.html#evidence) · [Record](https://tripofisch.com/sturgeon/lab-notebook/records/montezuma-demand-switch-20261229.json)
