# Could bottom currents returning from Elk Slough change Sutter’s false reversals?

[Sturgeon lab notebook](https://tripofisch.com/sturgeon/lab-notebook/fork-network-20261231.html) · Whole-system quality assessment · 2026-12-31 · completed

A layered current near the mouth of Elk Slough reduced Sutter discharge error by 0.44%. It left all 545 strong direction errors and slightly worsened Steamboat.

## Question

Does carrying opposite surface and bottom currents continuously through the observed side-arm junction reduce strong Sutter sign errors while preserving water and steady resistance?

## Method

Replace each selected current with upper and lower flows, coupled by vertical mixing and calibrated only to reproduce the existing steady resistance. Solve the surrounding 553-channel pressure correction with layer continuity at the internal junctions. Test independent layers only at the mouth, independent layers along Elk, continuity across the full junction and a limit with all bed drag on the lower current.

Verify a synthetic steady current, reversal and equal-drag identity. Generate all trajectories before scoring with the existing slough measurements. Reproduce every earlier control's support and error values first.

## Measured

Compare Sturgeon, the earlier replay and DSM2 with observed flow in m³/s. Require a valid slough stage, discharge and index velocity. Strong direction tests require measured speed above 0.05 m/s, discharge magnitude above 5 m³/s and consistent observed signs. Count a model conflict only beyond 5 m³/s in the opposite direction.

Check root mean square error over whole periods and each week, including water level in metres after removing its offset once over the full paired start. Pool only starts meeting the previous coverage screen.

## Results

The primary calculation lowered pooled Sutter discharge RMSE from 37.052 to 36.888 m³/s over 3,934 readings. September fell from 11.016 to 10.901, October from 38.605 to 38.433 and November from 50.666 to 50.459. DSM2 scored 33.249 pooled with 500 strong conflicts.

Steamboat rose from 22.471 to 22.530 m³/s across its two covered starts. Sacramento below Georgiana went from 48.327 to 48.377. The paired stage at Sutter worsened from 8.642 to 8.656 cm.

Mouth and Elk-only flow errors were 37.036 and 37.020 m³/s with 546 opposed each. Concentrating all wall drag near the bed scored 36.869 with 545 opposed.

During 6,819 net downstream steps at the mouth, the primary test produced 88 upstream surface steps. Peak counterflow ranged from 1.09 to 1.45 m³/s among the three starts. The model also produced counterflow during some upstream steps. The largest primary continuity residual was under 0.0000001 m³/s. The relative energy discrepancies were below one part in a trillion.

## Physics

Opposed currents can arise from momentum exchange alone. A field survey in 2017 documented upstream surface motion near a scour hole during an ebb. It gives no 2026 time series to verify this calculation.

## Prediction

The changes to the current at the mouth are small compared with the branch-scale error. These alternatives did not resolve the observed reversals.

## Decision

Reject all four new hydraulic variants. Test the flow split independently of the total incoming river supply.

## Limitations

Reference correction, 31 December 2026. Where this study compares the 553-channel Sturgeon replay with older DSM2 channel values, the September 3, October 3 and November 2 starts use different input archives. Sturgeon used nov19-frozen and the older reference used frozen-20261204. The station times match, but those comparisons cannot establish which solver wins on common inputs. Within-Sturgeon changes and direct comparisons to gauges are unaffected.

These are retrospective development starts on 3 September, 3 October and 2 November 2026. Their 15-minute samples and overlapping moving averages are dependent. No protected launch or operational forecast was opened.

The older measurement set has only 350 November quarters at Steamboat and no measured stage at Sacramento below Georgiana. Its unavailable stage check remains null and cannot pass. This is a linearized response test with equal layer areas and no measured density profile.

## Reproduction

Use the private open inputs and Python paths of fork_impedance_20261231. Set W and X to the original lab48 and lab49 folders. Include fork_supply_20261231, fork_network_20261231 and fork_inflow_20261231 on PYTHONPATH. FORKS and METER refer to the original lab216/forks and lab216/meter directories. Use new output directories.

Run test_layers.py, generate_layers.py FORKS OUT and grade_layers.py OUT METER. Read receipt.json for the five-minute conservation and pressure checks. The sign counts are based on net flow direction at channel 378.

## Record history

- 2026-12-31 · Registered the protocol before opening new results.
- 2026-12-31 · Reject all four new hydraulic variants. Test the flow split independently of the total incoming river supply.
- 2026-12-31 · Audited the input provenance in fork_project.py and qualified the inherited historical DSM2 reference. Original measurements and decisions are preserved.

[Evidence and original files](https://tripofisch.com/sturgeon/lab-notebook/fork-network-20261231.html#evidence) · [Record](https://tripofisch.com/sturgeon/lab-notebook/records/fork-network-20261231.json)
