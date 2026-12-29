# Do more correct six-minute calls actually find more distinct turns?

[Sturgeon lab notebook](https://tripofisch.com/sturgeon/lab-notebook/sweep-trial-episodes-20261229.html) · Bay-Delta water pathways · 2026-12-29 · completed

The apparent warning gain vanished when we counted one match per distinct episode. At equal budgets the two-reading average found 620 events against 633 for the original tide.

## Question

Which ranking would help if a visitor wanted one alert for each sustained period of opposing current?

## Method

Group consecutive same-sign observations above cutoff at both depths into separate episodes requiring two readings with exact expected spacing. Use the midpoint as the target. A scheduled alert can match at most one target of its sign within 30 minutes. Count the earlier joint forecast’s episodes on the full grid before looking at data. Compare calling each such midpoint against selecting the same number of distinct predicted margin peaks, with same-sign calls separated by at least 30 minutes. Test single-slot, adjacent minimum, adjacent average, triangular average and time-penalized margins. Select by strength then earlier time. For each sign find the maximum count of matches and among equal counts minimize absolute timing error by dynamic programming. Retain every forecast call even when the sampled record has gaps.

## Measured

At 2 cm/s require the full count of calls on every launch, no fewer matched episodes and no worse timing after charging 60 minutes per unmatched reference episode, in every group and after campaign omissions. Score both 15 and 60 minute match allowances as sensitivity, and 1 and 4 cm/s cutoffs. A missing observation can hide a real episode. Do not describe the resulting counts as physical false-alarm certainty.

## Results

Across 1,337 observed episodes the joint tide issued 877 midpoint alerts and matched 633 within 30 minutes at 2 cm/s. Single-slot peaks matched 632, adjacent minima 614, adjacent averages 620, the triangular average 614 and the time-penalized peak 422.

The adjacent average increased matches in the earlier Bay group from 176 to 185. It dropped inland from 92 to 74 and at the eight additional Bay instruments from 42 to 40. The inland penalty increased by 2.28 minutes per observed episode. A campaign omission cost as many as 19 matched episodes.

At a 15-minute matching allowance the single-slot method gained 19 and the adjacent average lost one. At 60 minutes they gained one and lost four respectively. At the original 30-minute allowance the average lost 35 at 1 cm/s and gained one at 4 cm/s.

## Physics

A forecast can spend many alerts on a long or strong reversal. More correct readings within that interval do little to find another episode elsewhere.

## Prediction

The time and speed cutoffs affect the apparent winner. No ranking satisfied the distinct-episode requirement. Gaps in the record can make a real forecast call appear unmatched.

## Decision

Reject the gain in point detections as evidence of more events found. Test adjustments of the original episode times without replacing whole predicted episodes.

## Limitations

Separate follow-up using only the 27 opened USGS starts, the earlier 30 and later nine NOAA coastal starts from modal-return, and the 14 opened sweep-trial stations. Keep the five earlier groups and the two additional groups separate. The original observations, masks, orientation, fitted interaction tide, history and issue cutoffs do not change. Recompute and check scores against the published or sealed controls. No newly held-out instruments or dates here. Exclude all reserved USGS and laboratory cases. Keep the limitations on delivery time and sensor accuracy. Historical fits of velocity at two depths do not establish a change in discharge, salt transport or the operational model. Phase and event tests are follow-ups after the point rankings. Keep the same eligible launch list. Score six-minute instruments and fifteen-minute instruments separately and retain the seven survey groups. These are development comparisons.

## Reproduction

Use the study guide and pinned inputs. Preserve the case clocks, station exclusions and earlier controls. Recreate intermediate arrays in separate private scratch.

## Record history

- 2026-12-29 · Registered the method and acceptance tests before looking at its results.
- 2026-12-29 · Recorded the results and the decision. No deployed settings changed.

[Evidence and original files](https://tripofisch.com/sturgeon/lab-notebook/sweep-trial-episodes-20261229.html#evidence) · [Record](https://tripofisch.com/sturgeon/lab-notebook/records/sweep-trial-episodes-20261229.json)
