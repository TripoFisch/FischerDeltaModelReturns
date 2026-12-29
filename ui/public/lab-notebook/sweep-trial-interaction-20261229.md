# Do sideways currents improve speed estimates at new coastal instruments?

[Sturgeon lab notebook](https://tripofisch.com/sturgeon/lab-notebook/sweep-trial-interaction-20261229.html) · Bay-Delta water pathways · 2026-12-29 · completed

The interaction between the daily tides reduced speed error at all eight additional Bay sites and four of six other sites. The Bay gain averaged 8.3%.

## Question

The interaction between once- and twice-daily tidal motion helped in 57 of 66 earlier comparisons. Does this hold at additional locations?

## Method

Use the frozen two-band interaction and earlier joint model. Compare the original axial and transverse components of the two half-depth means, common flow, shear, signed reversal counts and turn times at the exact observed minutes. Also compare the spin model, seven-frequency fit and holding the most recent valid scheduled profile. No site choices after scoring.

## Measured

Evaluate separately inside and outside San Francisco Bay. Compare equal-weight launch averages and individual losses. Require lower axial and vector RMS for the 14 days, days 1–5 and day 14 and no individual fortnight axial loss above 5%. Check omission of each survey campaign and retain hold only for valid final readings. Require flood and ebb timing with unmatched turns charged 90 minutes to be no worse and 2 cm/s signed hits at least as high with no additional false calls. Retain 1 and 4 cm/s. Preserve results even if the duration, event or instrument criteria fail. No production change.

## Results

Across eight Bay instruments, 14-day along-channel RMS error fell from 6.372 to 5.842 cm/s. Holding the last reading gave 53.605 cm/s. For days 1–5 the tidal estimates gave 6.342 and 5.765 cm/s. Day 14 fell from 5.986 to 5.208. Full vector error fell from 6.925 to 6.406.

At Dumbarton Bridge error fell from 8.666 to 7.222 cm/s. At Brooklyn Basin the change was only 3.297 to 3.295. Outside the Bay the group average fell from 15.454 to 14.032 cm/s against 58.406 for holding. Most of that gain came at the south entrance to San Juan Channel, 45.50 to 37.48 cm/s. Omitting Puget Sound still left a gain of 0.155 cm/s.

Bay detections rose from 184 to 199 of 638 oppositions at 2 cm/s and false calls fell from 120 to 113. Flood and ebb penalties fell from 13.15 and 12.44 minutes to 12.54 and 12.03. Outside the Bay hits rose from 117 to 127 of 708, false calls rose from 119 to 126 and flood timing worsened from 17.18 to 17.46 minutes. Removing the 2013 Bay campaign left one additional false call in 2012.

The earlier spin and seven-frequency fits gave Bay errors of 6.110 and 8.598 cm/s. The interaction beat holding at every station. No loss to the joint method reached 1%.

## Physics

The changing angle between the two tidal bands carries useful information about motion along a channel. Sensitivity to site and survey remains large.

## Prediction

The gain in the Bay extended across all eight new locations. The outside warning and flood timing requirements failed, and omission of one Bay campaign changed the warning conclusion.

## Decision

Keep this as a leading research candidate for predicting speed. Require evidence of safe timing and detection before adopting it in the model.

## Limitations

Use the NOAA CO-OPS historical current survey catalogue already archived by projected-tide. Exclude all stations used in the 39-deployment comparison and every station with earlier profiles in current-transfer, projected-tide, turn-transfer and paired-survey. Select in ascending ID order. Check up to eight sufficiently long deployments each for SFB12, SFB13, PUG17, CLR22, CAB14 and NYH19, seeking four eligible per Bay campaign and two per other campaign. Apply the 43-day catalogue, 42-day data, six-minute cadence, upward-looking direction, flood-axis and 6–60 quality-bin tests in paired-survey. Use only the 28-day history before each launch and known tidal clocks. Require 80% of both the first 21 and the final seven training days for each view, and 80% of the verification period. Skip unsupported cases. Freeze predictions for all 20,160 future minutes and copy the seal digest off the compute host before requesting the two target weeks. Use the actual minute of each observation. Preserve gaps, exclusions and revised archival status. Survey dates can overlap earlier campaigns. These are new instrument locations within this comparison and retrospective launches. Operational receipt delays are unknown. No measured velocity result establishes flow across the entire channel, fishing success, a salinity forecast or a head-to-head with DSM2. Leave earlier USGS and laboratory reservations closed.

## Reproduction

Use the study guide and pinned inputs. Preserve the case clocks, station exclusions and earlier controls. Recreate intermediate arrays in separate private scratch.

## Record history

- 2026-12-29 · Registered the method and acceptance tests before looking at its results.
- 2026-12-29 · Recorded the results and the decision. No deployed settings changed.

[Evidence and original files](https://tripofisch.com/sturgeon/lab-notebook/sweep-trial-interaction-20261229.html#evidence) · [Record](https://tripofisch.com/sturgeon/lab-notebook/records/sweep-trial-interaction-20261229.json)
