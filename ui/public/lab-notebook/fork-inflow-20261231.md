# Does the tidal reversal persist with enough water from Freeport?

[Sturgeon lab notebook](https://tripofisch.com/sturgeon/lab-notebook/fork-inflow-20261231.html) · Whole-system quality assessment · 2026-12-31 · completed

At every one of October's 200 false Sutter reversals, measured and modeled Freeport supply were both high. The Sacramento branch took almost exactly the water missing from the two sloughs on average.

## Question

Do the false reversals occur while both models underestimate incoming water, or when they have enough water upstream?

## Method

Retrieve the exact event series at Freeport, above the Delta Cross Channel and below Georgiana. Check the station identities, flags, timestamp and units, and compare every common discharge to the original archive. Keep the new publication separate.

Compare the preceding 100 quarters of flow at the upstream gauge for each current-confirmed Sutter conflict. Use the historical field study's approximate 200 and 210 m³/s reference values as bands. Count the simultaneous signs of the two sloughs and the Sacramento above the Cross Channel, retaining slack separately.

## Measured

Compare Sturgeon, the earlier replay and DSM2 with observed flow in m³/s. Require a valid slough stage, discharge and index velocity. Strong direction tests require measured speed above 0.05 m/s, discharge magnitude above 5 m³/s and consistent observed signs. Count a model conflict only beyond 5 m³/s in the opposite direction.

Report complete 25-hour mean supply, its bias and cross-band agreement, unfiltered discharge, centered stage, simultaneous signed currents and the four-station balance.

## Results

The new pages recovered 1,315 simultaneous four-station readings in September and 1,306 in October. November still had 337. Every overlapping discharge matched the earlier publication. The RMS errors in the four-station residual were 23.00, 32.74 and 40.42 m³/s, compared with DSM2's 34.84, 42.54 and 51.77.

At the 200 October conflicts, mean measured Freeport flow was 296.76 m³/s over the preceding 25 hours and Sturgeon supplied 297.33. Sturgeon was short 13.09 m³/s at Sutter and 2.77 at Steamboat, and high by 16.05 above the gate on their complete rolling windows. At its 175 conflicts, DSM2 was 13.16 and 4.22 short and 16.99 high.

Across 1,179 October quarters with strong velocities at both sloughs, the measured Steamboat current alone reversed at 253. Sturgeon reversed both sloughs with the Sacramento still flowing downstream at 182, compared with zero observed and 153 for DSM2.

Only 166 of November's 345 direction conflicts had complete preceding Freeport observations. Of these 99 had the same flow band and 67 a lower modeled band. The average inflow deficit was 2.98 m³/s, while the Sutter deficit was 15.45. Only 22 of these had full Steamboat windows.

Sturgeon beat DSM2 on both flow and centered stage at the three newly recovered stations on all three starts. In October downstream of Georgiana this was 48.34 versus 56.59 m³/s, and 8.7 versus 11.4 cm.

## Physics

The pattern in October points to water division and the local tidal response. An upstream error may contribute in November. A moving mean can conceal errors in the instantaneous wave.

## Prediction

These are verification records, including the new stage checks. No measured future discharge can be used as forcing in a live prediction.

## Decision

Keep the shared upstream supply. Target junction exchange and the different responses of the two branches next.

## Limitations

Reference correction, 31 December 2026. Where this study compares the 553-channel Sturgeon replay with older DSM2 channel values, the September 3, October 3 and November 2 starts use different input archives. Sturgeon used nov19-frozen and the older reference used frozen-20261204. The station times match, but those comparisons cannot establish which solver wins on common inputs. Within-Sturgeon changes and direct comparisons to gauges are unaffected.

These are retrospective development starts on 3 September, 3 October and 2 November 2026. Their 15-minute samples and overlapping moving averages are dependent. No protected launch or operational forecast was opened.

The public pages represent the same gauges, not independent physical instruments. Levels use different vertical reference heights and only their variation is compared. The main river gauge is downstream of the fork. The published inflow scales indicate physical context rather than a sharp threshold.

## Reproduction

Use the private open inputs and Python paths of fork_impedance_20261231. Set W and X to the original lab48 and lab49 folders. Include fork_supply_20261231, fork_network_20261231 and fork_inflow_20261231 on PYTHONPATH. FORKS and METER refer to the original lab216/forks and lab216/meter directories. Use new output directories.

Run get_inflow.py SOURCE on the archived public pages and grade_inflow.py SOURCE FORKS METER OUT. Retain the exact six source files identified by pages.json. A later revision is a separate comparison.

## Record history

- 2026-12-31 · Registered the protocol before opening new results.
- 2026-12-31 · Keep the shared upstream supply. Target junction exchange and the different responses of the two branches next.
- 2026-12-31 · Audited the input provenance in fork_project.py and qualified the inherited historical DSM2 reference. Original measurements and decisions are preserved.

[Evidence and original files](https://tripofisch.com/sturgeon/lab-notebook/fork-inflow-20261231.html#evidence) · [Record](https://tripofisch.com/sturgeon/lab-notebook/records/fork-inflow-20261231.json)
