# Does a salt pulse repeat across successive tidal days?

[Sturgeon lab notebook](https://tripofisch.com/sturgeon/lab-notebook/salt-rank-transfer-20261230.html) · Whole-system quality assessment · 2026-12-30 · completed

Requiring the same salt pattern across recent tides reduced the number of large five-day losses from five to three. The pattern alone still failed the local safeguard.

## Question

Do the salt contrasts that survive several tides give a safer five-day forecast than repeating the latest distribution?

## Method

Revisit the same six permitted hydraulic replays without touching the observation archive during prediction. Recreate all rank and uniform controls and their earlier eligibility. Use a half-strength rank departure with the original 120-hour relaxation. Compare the centered mismatch between the opening modeled day and the observed distributions in each of the last three 25-hour days. Require 75 paired quarters in every day used. Keep the original uniform control when there are fewer than two valid days or the latest is missing.

Test three options. First, take the median of the latest two or three eligible shape departures by rank and center it. Second, apply only the part of the latest departure that agrees in sign and size across those days, the smallest common absolute departure with the same sign. Center again. Third, let the recent observed shape expand or contract with the subsequent modeled tide through a moving quantile match. Within a centered 25-hour window scale the median opening shape departure by the smaller of one and the local-to-opening model standard deviation ratio. Subtract the block average to isolate the shape. Treat ties fairly. Do not invent a pulse in flat water. Keep all controls and report changes in block crossings, negative clipping and total variation.

Repeat comparison with both station midpoint and hydraulic alone, day one, five days, day 14 and the full window. Score the previous paired DSM2 subset on both earlier horizons. Use identical dense observations, equal station-start weights, compare against uniform. Require both mean errors to fall, at least four improving starts per main horizon, no >5 percent RMSE regression on either five days or whole window and no reduction in QUAL wins. Report earlier and transfer date groups separately, omit-one-date and omit-one-station checks. Reused dates cannot authorize deployment.

## Measured

Errors, deterioration counts, support, discontinuity and clipping, including ANH, SSI, HUN, SJG and SRH where rank adjustment failed.

## Results

Three prior tidal days qualified at 216 combinations of site and start, and two days at two more. The common portion of their shapes reduced paired five-day RMSE from 285.24 to 281.17 µS/cm. Every start improved and so did every average after omitting one station or one date.

The remaining large losses were 8.89 percent at Sherman Island and 8.51 percent at Antioch on September 3, and 8.00 percent at Garwood Bridge on October 3. The median shape had nine large losses and sliding ranks had five. Both also worsened the full period at Rio Vista by over 5 percent on November 2.

Across 213 full periods the common shape lowered paired error from 309.76 to 308.33. It improved the earlier group from 347.47 to 346.25 and the transfer group from 262.02 to 260.32. No large full-period loss remained. The paired replay beat QUAL on 19 of 21 common starts and 13 of 15 in the narrower set.

Day 14 improved by only 0.10 µS/cm. The mean quarter-hour change across the fixed tidal block edges rose by 0.65 µS/cm for the common shape. The moving method reduced that change by 0.74.

## Physics

A repeated contrast in high and low salt does not guarantee the model gets the time of each pulse right. Moving ranks reduced jumps between blocks but still allowed the wrong size of swing.

## Prediction

This is a comparison with previously scored hydraulic replays. It shows a stable aggregate effect and local timing risk.

## Decision

Keep the common shape for research. Test whether modeled phase agreement can identify when to trust it. Do not apply any of the three adjustments operationally.

## Limitations

The historical comparison can depend on later hydraulic forcing. Agreement across earlier tides does not guarantee agreement after a flow change. No new observations are authorized.

## Reproduction

Use the shared salt transfer guide with pinned local tide inputs. Regenerate the forecast hashes before opening the paired measurements and comparing the saved files.

## Record history

- 2026-12-30 · Recorded controls, acceptance criteria and exclusions before inspecting the new test results.
- 2026-12-30 · Repeated all six predictions and the full matched scoring process. The original controls matched and all 19 shared tests passed.

[Evidence and original files](https://tripofisch.com/sturgeon/lab-notebook/salt-rank-transfer-20261230.html#evidence) · [Record](https://tripofisch.com/sturgeon/lab-notebook/records/salt-rank-transfer-20261230.json)
