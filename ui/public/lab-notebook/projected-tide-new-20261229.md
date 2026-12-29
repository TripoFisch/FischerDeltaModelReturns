# Do the reversal improvements persist at the Golden Gate, Alcatraz, Puget Sound and Long Island Sound?

[Sturgeon lab notebook](https://tripofisch.com/sturgeon/lab-notebook/projected-tide-new-20261229.html) · Bay-Delta water pathways · 2026-12-29 · completed

At six new instruments the shared estimate reduced velocity error and improved timing in both directions. It missed 15 more opposing readings than the unweighted pair.

## Question

The shared slack estimate helped the earlier NOAA and USGS stations. Will it forecast velocity at new instruments and dates with no local adjustments?

## Method

Use the six metadata-qualified sites only. Start SFB1203 on May 20 and SFB1204 on May 21 of 2012, PUG1502 on May 30 and PUG1503 on May 29 of 2015, LIS1001 on April 29 and LIS1013 on April 28 of 2010, UTC. Train on each first 28 days and evaluate the next 14. Before requesting targets, freeze all six minute offsets including holding, lunar, agreement, the two unweighted clocks, shared slack estimate as primary, and own-clock and fully weighted alternatives. Keep the primary near-surface bin exclusion, ±10 degree sensor headings, and inner-depth sample as secondary checks. Log any failing coverage or file bounds. No substitutes.

## Measured

Recompute the dual-clock current error, hits and false calls, original seven-frequency estimate, earlier agreement method and all available holding controls on identical timestamps. Require a lower average two-layer velocity RMS error across issues, lower day-14 error, no issue regression above 5%, no loss of correctly oriented detections, no increase in false opposing calls or missed-turn penalties for flood or ebb against the dual-clock result on these stations. Compare opposing directions at 2 cm/s in both layers and charge missed observed turns 90 minutes. Reconstruct the layer mean to 1e−12 m/s. Keep losses. Keep any failure visible. Compare with seven harmonics and holding as well as the two clocks.

## Results

Before requesting the target data, all six sites had forecasts sealed for each possible clock offset and all four depth or heading cases. The primary tests provided 20,156 measured velocity pairs. Four other readings lacked complete profiles.

Average 14-day RMS error was 75.67 cm/s holding, 9.70 for seven frequencies, 7.53 for the unweighted pair and 7.38 with the shared slack estimate. Day 14 fell from 7.04 to 6.99 versus the unweighted pair. Flood and ebb penalties went from 12.54 and 10.86 to 10.82 and 9.76 minutes. The one previously missed flood was recovered.

Near the Golden Gate, seven harmonics scored 15.66 cm/s, the unweighted pair 11.38 and the shared blend 11.18. Southwest of Alcatraz the same methods scored 9.90, 6.78 and 6.76. At Alki Point error rose by 0.14% relative to the unweighted pair.

The blend found 277 correctly oriented opposing readings of 1,048 versus 292, reducing false alarms from 263 to 203. At Alki Point alone detections fell from 161 to 146. Narrowing depth support or rotating the reference heading 10 degrees each way retained the RMS gains and the loss in detections.

## Physics

Velocity magnitude and timing transferred across independent surveys. Opposing-layer behavior proved more sensitive to deployment and depth.

## Prediction

The new estimate beat holding and the seven-frequency forecast at all six sites. Its primary gate against the unweighted pair failed on signed detections.

## Decision

Keep this as a promising velocity forecast. Do not promote it as an exchange model. Reopen these six only as development data for separately registered alternatives.

## Limitations

The two instruments within each estuary cover nearly the same tides. A final sample six minutes before the exclusive upper bound is the last scheduled slot and counts as complete. Predictions were generated from historical measurements and deterministic future times.

Historical NOAA research survey only. Use the preceding paired method with 80% coverage in each training fortnight, at least 80% of the scored 14 days, actual first and last valid frames each less than a sampling interval from the requested range ends, a complete six-minute clock allowing one-minute drift and prior bin and range screens. Primary score requires at least two sites and two different estuaries. This archive cannot prove the actual availability of readings at launch or establish a head-to-head against an issued service. No protected campaigns.

## Reproduction

Use the study guide and pinned inputs. Preserve the case clocks, station exclusions and earlier controls. Recreate intermediate arrays in separate private scratch.

## Record history

- 2026-12-29 · Registered the method and acceptance tests before looking at its results.
- 2026-12-29 · Recorded the results and the decision. No deployed settings changed.

[Evidence and original files](https://tripofisch.com/sturgeon/lab-notebook/projected-tide-new-20261229.html#evidence) · [Record](https://tripofisch.com/sturgeon/lab-notebook/records/projected-tide-new-20261229.json)
