# Can the 72-hour flow response survive missing data, gauge error and delayed telemetry?

[Sturgeon lab notebook](https://tripofisch.com/sturgeon/lab-notebook/freeport-operator-stress-20261229.html) · Bay-Delta water pathways · 2026-12-29 · completed

The calibrated discharge estimate survived a day of delay but remained sensitive to bad time labels.

## Question

The three-day response improved all 48 weekly checks, but the same 24 replays informed earlier development. A short fit could depend on ideal data delivery.

## Method

Freeze the three-day, seven-day and unmodified flow methods. Withhold the final 1, 6, 12 or 24 hours of both prelaunch predictors without shortening the training interval. Remove every fourth group of three hours in a separated case. Independently shift only prelaunch or both sets of measurements by 15 minutes either way, and perturb amplitude by 3%. For clock shifts remove the last unavailable sample. Report loss of usable support. Evaluate full, first and second week and day 14. Compare signed flow outside slack and skill over the last available meter.

## Measured

Require 80% of a full 14 days per site and ≥90% of 21-day fit readings with no gaps longer than 12 h. Show exception counts. Score raw RMSE and bias by station and start, day 14, both weeks and the full window. Compare against persistence, a 25-hour level alone and available paired solver or issued references with exact support. Require lower mean and median, no individual weekly loss over 5% against the reference and gains in both periods before follow-up. Check 15-minute clock offsets, ±3% observation scale, and the original USGS quality flags. A gauge-output win cannot establish a change to hydraulic transport.

## Results

Stopping the three-day fit 1, 6, 12 or 24 hours earlier gave 117.94, 116.81, 116.28 and 116.54 m³/s mean error against 265.82 unadjusted. All four improved all 24 full records. A ±3% scale error in fitting also retained 24 wins.

Removing three hours in every twelve caused all 24 fits to revert to raw flow. An earlier quarter-hour shift only during fitting created one 31.44% loss despite mean error of 155.23. Shifting both history and target is a different test.

## Physics

A repeated gap invalidates every centered 25-hour mean even if most readings are good.

## Prediction

A stale full record performed better here than one with a misdated instrument. The three-day uncertainty tests complement the seven-day comparison.

## Decision

Keep the output correction under test and check new ways to handle sparse readings. Never shift verification to favor a forecast.

## Limitations

Use exact USGS instantaneous discharge 00060 and 15-minute UTC targets. New pulls exclude 2025. The 2026 historical windows overlap earlier work. Hold the 2024 sites closed until the 2026 method is rerunnable, and avoid previously protected dates. Separate archive timestamp, actual delivery, measured point flow, depth-mean predictions and filtered boundary. Label every reconstructed driver. No change to operations or to the salinity input. Preserve gauge gaps and qualifications.

## Reproduction

Use the study guide and pinned inputs. Preserve the case clocks, station exclusions and earlier controls. Recreate intermediate arrays in separate private scratch.

## Record history

- 2026-12-29 · Registered the method and acceptance tests before looking at its results.
- 2026-12-29 · Recorded the results and the decision. No deployed settings changed.

[Evidence and original files](https://tripofisch.com/sturgeon/lab-notebook/freeport-operator-stress-20261229.html#evidence) · [Record](https://tripofisch.com/sturgeon/lab-notebook/records/freeport-operator-stress-20261229.json)
