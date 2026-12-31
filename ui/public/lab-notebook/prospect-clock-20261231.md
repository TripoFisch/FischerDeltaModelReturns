# When did Miner Slough’s current grow relative to the tide?

[Sturgeon lab notebook](https://tripofisch.com/sturgeon/lab-notebook/prospect-clock-20261231.html) · Whole-system quality assessment · 2026-12-31 · completed

Both measured flow and index velocity changed relative to the downstream tide around September 22. Miner’s relative variation doubled and Sutter’s nearly halved. A rating change alone is an unlikely explanation.

## Question

Does the increase in measured discharge coincide with a change in actual current speed between September and October?

## Method

Use the unflagged event records at MIR, SUT and RYF with no model data. Compare 25-hour periods over September 3 to October 17 and move the origin by half a window. Require at least 90 of 100 shared readings. The added public measurement interval is marked as seen for future trials.

Find the largest positive step in the log of Miner variability relative to Ryer, comparing three windows before and three after. Repeat for index velocity. Check the relative level tide and the ratio of discharge to speed variability as separate evidence.

## Measured

Ratios of 25-hour standard deviations of discharge, index current and level at each slough compared with Ryer. Separately check paired speed and discharge signs and changes in their ratio.

## Results

All nine values at both shared publication endpoints matched exactly. All 83 windows across both alignments met coverage. No strong measured discharge contradicted the reported direction of the index current.

The largest transition was centered near 02:00 UTC on September 22 on the original clock and 14:30 UTC on the shifted one, for both discharge and speed. The result was unchanged by matching exact daylight-season publication boundaries.

Across the adjacent groups of three windows, the Miner-to-Ryer discharge variation ratio rose from 0.041 to 0.089 and the speed ratio rose from 0.435 to 0.917. The stage variation ratio fell from 0.994 to 0.912. The ratio of discharge to speed variability at Miner changed only from 309 to 316 m².

The Sutter-to-Ryer flow ratio fell from 0.0166 to 0.0089 and the speed ratio from 0.249 to 0.138. The relative Miner discharge variation remained near 0.089 in the October 11 window.

## Physics

A weaker upstream current and stronger downstream current are physically consistent with a newly accessible tidal volume. An exact date of construction or an independent instrument calibration cannot be established this way.

## Prediction

No model output or retrospective fit was used. This checks the timing of a change in the environment and the instrumentation.

## Decision

Treat September as an earlier physical regime and November as a later one in the separate storage diagnostic. Preserve October as an uncertain transition check. Do not set an operational switch date from this result.

## Limitations

The public interval September 17 through October 3, 2026 is now seen for MIR, SUT and RYF instrument continuity. The September 18 model, protected water archives and all other stations were left closed. Do not treat these particular readings as an unseen test.

Discharge and velocity are not independent when the velocity is used to derive discharge. These spatial and timing checks do not identify the event that changed the currents.

## Reproduction

Set PYTHONPATH to the project Python package and sutter_meter_coverage_20261230. Run gauge_step.py PAGE DOWNSTREAM METER OUT using the archived CDEC event file specified in summary.json, the six earlier downstream files and the earlier slough meter files.

## Record history

- 2026-12-31 · Registered the protocol before opening new results.
- 2026-12-31 · The servlet began and ended each requested page at 23:00 on the preceding fixed-standard-time date during daylight saving time. Verify the actual shared endpoints at 07 UTC and repeat without shifting the observed times. The initial transition estimates were 02:00 and 14:30 UTC on September 22.
- 2026-12-31 · Treat September as an earlier physical regime and November as a later one in the separate storage diagnostic. Preserve October as an uncertain transition check. Do not set an operational switch date from this result.

[Evidence and original files](https://tripofisch.com/sturgeon/lab-notebook/prospect-clock-20261231.html#evidence) · [Record](https://tripofisch.com/sturgeon/lab-notebook/records/prospect-clock-20261231.json)
