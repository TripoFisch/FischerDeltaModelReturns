# Does the two-part tract work in other fortnights?

[Sturgeon lab notebook](https://tripofisch.com/sturgeon/lab-notebook/franks-additional-windows-20261228.html) · Delta salinity · 2026-12-28 · completed

The fixed split failed the additional-period requirement. Both target gauges got worse in August.

## Question

Do the gains at Holland Cut and Bacon Island persist outside the four development periods? What happens at False River, Dutch Slough and elsewhere?

## Method

Freeze August 19 and October 18, 2026 at 08 UTC, each 336 hours with a seven-day water warmup. These targets do not overlap the four development windows. Reuse frozen-20261204 package ba6a3d45 on the compute guest. Run the tagged 2.1.3 own-water replay, unchanged salt initialization at issue only, then the identical mixed control, neutral remix and +1 m primary split. Do not retune after seeing the earlier scores. Record observations only at matching 15-minute times and flag the eight stations withheld from initialization. Use the same 43-site and lead checks as the original trial.

## Measured

Stop on any earlier numerical guard failure, mismatched hashes, or unavailable inputs. Require 24 observations per site and band. Require both target stations to improve full-period RMSE, MAE and week-two RMSE at both starts, with no eligible full-period regression over 5% across the network. List every loss and all comparisons to holding the last available issue-time reading within six hours. No substitutions if a start is sparse. Even a pass only qualifies the split as a local research candidate pending independent field and forecast checks.

## Results

On August 19 Bacon Island RMSE rose from 96.55 to 99.65 µS/cm. Holland rose from 119.82 to 123.15. Holding the last reading scored 12.21 and 22.63 respectively.

On October 18 Bacon improved from 90.39 to 75.23 and Holland from 54.86 to 46.71. Only Holland beat holding steady.

Neither period had a full-length station regression above 5%. The neutral control reproduced exactly.

## Physics

Water remained the same between treatments. The split changes which side supplies outgoing tracer.

## Prediction

Each site met its three error criteria on one of two starts. Both were required.

## Decision

Reject promotion. Investigate the opposite August result.

## Limitations

Historical boundary inputs mix reconstructed and observed conditions. No new DSM2 conductivity forecast is available. These are additional historical replays from the same archive with possible prior exposure in other studies. No protected forward or marsh holdout, deployment or practical forecast claim. Freeze the earlier audit and solver files with the package digest before scoring.

These targets are disjoint from the original four. The archive and model family are shared. Water warmup begins seven days before issue.

## Reproduction

Follow reproduce.md in tools/validation/bay_franks_20261228. The receipts link the previous inputs, archived outputs and exact solver version.

## Record history

- 2026-12-28 · Registered before examining new results.
- 2026-12-28 · Completed locally on the research server after 2.1.3. Reject promotion. Investigate the opposite August result.

[Evidence and original files](https://tripofisch.com/sturgeon/lab-notebook/franks-additional-windows-20261228.html#evidence) · [Record](https://tripofisch.com/sturgeon/lab-notebook/records/franks-additional-windows-20261228.json)
