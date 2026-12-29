# Can a different split at slack rescue the detections lost in the new surveys?

[Sturgeon lab notebook](https://tripofisch.com/sturgeon/lab-notebook/projected-tide-strength-20261229.html) · Bay-Delta water pathways · 2026-12-29 · completed

Borrowing the slower-flow vertical contrast brought back just two correct detections in the six-survey comparison and introduced a large site loss.

## Question

Fifteen correct detections disappeared off Alki Point in the new transfer. Would using a different vertical response while keeping the improved mean restore them?

## Method

Keep the shared slack forecast of mean speed throughout. Test borrowing the unweighted vertical split, the weighted vertical split, and the mean of the two splits. As a second alternative, keep the unweighted flow and apply the shared split. Recompute the earlier issue controls, then use the same sealed predictions from the six new surveys. Match valid timestamps and compare the three cohorts separately.

## Measured

Reproduce the prior dual-clock current error, hits and false calls, original seven-frequency estimate, earlier agreement method and all available holding controls on identical timestamps. Require a lower average two-layer velocity RMS error across issues, lower day-14 error, no issue regression above 5%, no loss of correctly oriented detections, no increase in false opposing calls or missed-turn penalties for flood or ebb against the dual-clock result in both samples. Compare opposing directions at 2 cm/s in both layers and charge missed observed turns 90 minutes. Reconstruct the layer mean to 1e−12 m/s. Keep losses. No promotions on reused dates. Also report each method against the shared slack estimate.

## Results

With the shared mean, substituting the unweighted split detected 278 rather than 277 correct opposing readings, with 234 false calls instead of 203. The fully slack-weighted split recovered 279, with 217 false alarms and one site worse by over 5% against the unweighted pair.

Averaging the two splits reduced velocity error from 7.384 to 7.365 cm/s in those six surveys. It lost five correct detections, added eight false calls and increased mean error on both earlier cohorts.

The weighted split increased correct detections from 582 to 625 at the earlier NOAA instruments and 318 to 355 at USGS. It also raised false calls from 509 to 553 and 402 to 439. Reverting only the shared mean left 271 correct detections in the six-survey comparison.

## Physics

Vertical contrast and mean phase are both necessary for a reversal. Their apparent benefit changes between deployments.

## Prediction

No exchange of the two estimates cleared the detection and error criteria across all three sets.

## Decision

Reject replacing the split in isolation. Keep the recorded survey losses.

## Limitations

All 47 windows had been opened when these follow-ups were designed. They provide a robustness check only.

Use the 41 development windows and six additional surveys after the original test was recorded. These are now development data. Keep all 47 issues and the original controls, report each cohort separately. Estimate weights and scales from prior measurements or from the two forecast columns. No new inputs at verification. Use paired scores, including holding on 46 issues. No additional forecast-provider data are available.

## Reproduction

Use the study guide and pinned inputs. Preserve the case clocks, station exclusions and earlier controls. Recreate intermediate arrays in separate private scratch.

## Record history

- 2026-12-29 · Registered the method and acceptance tests before looking at its results.
- 2026-12-29 · Recorded the results and the decision. No deployed settings changed.

[Evidence and original files](https://tripofisch.com/sturgeon/lab-notebook/projected-tide-strength-20261229.html#evidence) · [Record](https://tripofisch.com/sturgeon/lab-notebook/records/projected-tide-strength-20261229.json)
