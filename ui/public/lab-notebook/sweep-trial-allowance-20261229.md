# Can we locate more opposing currents with the same number of calls at new gauges?

[Sturgeon lab notebook](https://tripofisch.com/sturgeon/lab-notebook/sweep-trial-allowance-20261229.html) · Bay-Delta water pathways · 2026-12-29 · completed

With the original number of warnings, ranking by the weaker layer gained 12 correct calls in San Francisco Bay and five elsewhere.

## Question

Does ranking by the slower depth advance the detection of opposite currents without increasing how often we call them?

## Method

Use the saved interaction and joint forecasts on a six-minute grid. Repeat the weaker-layer ranking from modal-return and compare it with ranking by paired probability and by expected excess. Define the count from the joint forecast for all scheduled minutes without target data. Match a unique observation per slot, report dropped matches and evaluate adjacent pairs on regular six-minute readings as well as single profiles.

## Measured

At 2 cm/s require identical retained counts, no lost hits and no additional false alerts for each group and campaign omission, on single and adjacent readings. Repeat at 1 and 4 cm/s. Reject if the allowance changes. Report both groups and any site losses.

## Results

The method retained all 304 Bay calls. It identified 196 of 638 opposing profiles versus 184 with the joint tide, reducing false calls from 120 to 108. Elsewhere it identified 121 of 708 versus 116, cutting false calls from 115 to 110 at the same 231 calls.

Requiring a second adjacent opposing reading raised the relative gain to 13 in the Bay and six outside it. The gain at 2 cm/s survived every campaign omission. Redwood Point lost one single-reading detection. Outside the Bay at 4 cm/s the sustained measure lost one.

Ranking by probability or expected excess changed Bay single-reading hits to 187 and 183. Elsewhere those alternatives fell to 85 and 82. The matching retained all unique valid profiles. Two instruments had minute offsets as large as five minutes.

## Physics

A strong reversal signal needs sufficient speed in the weaker of two opposing layers. Ranking that margin uses information close to the sign change.

## Prediction

The weaker-layer rule met the primary equal-count test on this sample. Many oppositions still went undetected and a higher threshold reversed one result. Exact-minute and slot-based calls can differ.

## Decision

Keep the equal-count method for further comparisons. Test a duration-aware ranking and retain the unsuccessful probability rankings.

## Limitations

Use the NOAA CO-OPS historical current survey catalogue already archived by projected-tide. Exclude all stations used in the 39-deployment comparison and every station with earlier profiles in current-transfer, projected-tide, turn-transfer and paired-survey. Select in ascending ID order. Check up to eight sufficiently long deployments each for SFB12, SFB13, PUG17, CLR22, CAB14 and NYH19, seeking four eligible per Bay campaign and two per other campaign. Apply the 43-day catalogue, 42-day data, six-minute cadence, upward-looking direction, flood-axis and 6–60 quality-bin tests in paired-survey. Use only the 28-day history before each launch and known tidal clocks. Require 80% of both the first 21 and the final seven training days for each view, and 80% of the verification period. Skip unsupported cases. Freeze predictions for all 20,160 future minutes and copy the seal digest off the compute host before requesting the two target weeks. Use the actual minute of each observation. Preserve gaps, exclusions and revised archival status. Survey dates can overlap earlier campaigns. These are new instrument locations within this comparison and retrospective launches. Operational receipt delays are unknown. No measured velocity result establishes flow across the entire channel, fishing success, a salinity forecast or a head-to-head with DSM2. Leave earlier USGS and laboratory reservations closed.

## Reproduction

Use the study guide and pinned inputs. Preserve the case clocks, station exclusions and earlier controls. Recreate intermediate arrays in separate private scratch.

## Record history

- 2026-12-29 · Registered the method and acceptance tests before looking at its results.
- 2026-12-29 · Recorded the results and the decision. No deployed settings changed.

[Evidence and original files](https://tripofisch.com/sturgeon/lab-notebook/sweep-trial-allowance-20261229.html#evidence) · [Record](https://tripofisch.com/sturgeon/lab-notebook/records/sweep-trial-allowance-20261229.json)
