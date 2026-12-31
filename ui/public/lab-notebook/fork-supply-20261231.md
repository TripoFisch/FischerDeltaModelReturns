# Do Sutter Slough’s false current reversals follow the real gate schedule?

[Sturgeon lab notebook](https://tripofisch.com/sturgeon/lab-notebook/fork-supply-20261231.html) · Whole-system quality assessment · 2026-12-31 · completed

Gate closures did not consistently explain the false reversals at Sutter. In October all 200 strong conflicts happened with the gates open. November had conflicts under both gate settings.

## Question

Does the documented Delta Cross Channel gate timing separate a missing water-supply effect from a local physical response?

## Method

Trace the main river from channel 414 at Freeport past nodes 339 and 340, which feed 379 and 383. Channel 421 reaches node 342, the branch to the Delta Cross Channel (365). The next river segment reaches the Georgiana diversion (366) at 343. Sacramento flow below this second diversion is measured in 423.

Replicate the prior scores, convert Reclamation's published gate operations from local Pacific time and separate the hour on each side of each gate action. Shift the log one hour each way as a sensitivity test. Sum incoming Freeport flow less Sutter, Steamboat and Sacramento above the Cross Channel, retaining only simultaneous measurements.

## Measured

Compare Sturgeon, the earlier replay and DSM2 with observed flow in m³/s. Require a valid slough stage, discharge and index velocity. Strong direction tests require measured speed above 0.05 m/s, discharge magnitude above 5 m³/s and consistent observed signs. Count a model conflict only beyond 5 m³/s in the opposite direction.

Report the simultaneous residual and its 25-hour moving mean over complete windows.

## Results

All 3,907 strong Sutter observations were downstream. Sturgeon disagreed at 545 and DSM2 at 500. The September open period had no conflicts across 1,331 strong readings.

October had 200 of 949 opposed with the gates open and none of 375 closed. DSM2 had 175 and zero. Shifting the gate times by an hour in either direction left these counts unchanged.

November had 140 of 535 opposed with the gates open, 191 of 669 closed and 14 of 32 around changes. DSM2 had 121, 192 and 12. A one-hour shift changed the open Sturgeon count to 142 in either direction, with the closed count unchanged.

The earlier archive had no complete four-station samples in September or October. Across 337 simultaneous November readings, the flow budget differed from measurements by 40.42 m³/s RMS for Sturgeon and 51.77 for DSM2. Over the 94 complete 25-hour windows the errors fell to 6.45 and 5.95.

## Physics

The October observations contradict the idea that closures alone cause the missing downstream flow. The November difference between open and closed periods is small.

## Prediction

An observed gate history helps identify timing. Operating events may be unknown when issuing a forecast.

## Decision

Reject a closure-only adjustment. Restore the four-station comparison from public measurement pages before changing the incoming supply.

## Limitations

Reference correction, 31 December 2026. Where this study compares the 553-channel Sturgeon replay with older DSM2 channel values, the September 3, October 3 and November 2 starts use different input archives. Sturgeon used nov19-frozen and the older reference used frozen-20261204. The station times match, but those comparisons cannot establish which solver wins on common inputs. Within-Sturgeon changes and direct comparisons to gauges are unaffected.

These are retrospective development starts on 3 September, 3 October and 2 November 2026. Their 15-minute samples and overlapping moving averages are dependent. No protected launch or operational forecast was opened.

Only six October gauge values in the closed state survived in the gate-channel series. Local oscillations need not imply net passage. Reach storage, diversion and sensor error contribute to the four-station residual.

## Reproduction

Use the private open inputs and Python paths of fork_impedance_20261231. Set W and X to the original lab48 and lab49 folders. Include fork_supply_20261231, fork_network_20261231 and fork_inflow_20261231 on PYTHONPATH. FORKS and METER refer to the original lab216/forks and lab216/meter directories. Use new output directories.

Run gate_check.py FORKS METER OUT. The protocol links the Reclamation log and scheduling notice. Read shift zero for the principal result.

## Record history

- 2026-12-31 · Registered the protocol before opening new results.
- 2026-12-31 · Reject a closure-only adjustment. Restore the four-station comparison from public measurement pages before changing the incoming supply.
- 2026-12-31 · Audited the input provenance in fork_project.py and qualified the inherited historical DSM2 reference. Original measurements and decisions are preserved.

[Evidence and original files](https://tripofisch.com/sturgeon/lab-notebook/fork-supply-20261231.html#evidence) · [Record](https://tripofisch.com/sturgeon/lab-notebook/records/fork-supply-20261231.json)
