# Why did the fixed warning budget work here but fail elsewhere?

[Sturgeon lab notebook](https://tripofisch.com/sturgeon/lab-notebook/sweep-trial-margin-20261229.html) · Bay-Delta water pathways · 2026-12-29 · completed

Averaging the current margin with a neighboring one found 135 additional sustained readings in the pooled comparison. One forecast lacked a corresponding observation and the gain did not hold across groups.

## Question

Does a ranking that uses the adjacent tidal motion improve the chance of finding an opposition that lasts for more than one sample?

## Method

For every scheduled slot form both signed margins of opposing velocity. For each direction take the smaller of the local margin and the better neighboring margin. Rank the strongest direction per slot subject to the previous joint forecast count. Compare a second variant ranking on the mean of the local and better adjacent margins. Use actual six- or fifteen-minute spacing and unique slots. Retain all calls and score both every reading and strictly adjacent pairs, with no interpolation across an irregular interval. Keep results separate from rankings frozen before the last set of observations.

## Measured

Require exactly matched counts and no losses in sustained signed hits at any group or campaign omission at 2 cm/s against both the original joint and single-slot margin. Require no losses in isolated-plus-sustained hits either. Report station, 1 and 4 cm/s losses. An individual profile is not an independent event.

## Results

The joint tide made 3,870 scheduled calls at 2 cm/s. It found 1,705 sustained opposing profiles. A single-slot margin found 1,763. The paired minimum and average found 1,824 and 1,840, each with 3,869 comparable calls. The missing call prevents a strict equal-count claim.

The inland count rose from 240 to 288 with the minimum and 284 with the average. In the later external group the joint method found 20, the single margin 18, the minimum 17 and the average 16. At the six additional external instruments the same counts were 110, 116, 115 and 113.

Counting isolated readings too, the average reached 1,969 correct versus 1,869 for the joint model. At the 1 and 4 cm/s cutoffs it gained 169 and 87 sustained hits overall. Some campaign omissions still lost up to four sustained or five total correct calls at the primary cutoff.

## Physics

Giving weight to nearby predicted motion favors a lasting opposition. It also rewards many readings in a single long episode.

## Prediction

Both alternatives failed the strict matched-count and group checks. Totals combine different instrument cadences and can overweight longer events.

## Decision

Check complete-count launches separately and count one match per distinct episode before judging the gain.

## Limitations

Separate follow-up using only the 27 opened USGS starts, the earlier 30 and later nine NOAA coastal starts from modal-return, and the 14 opened sweep-trial stations. Keep the five earlier groups and the two additional groups separate. The original observations, masks, orientation, fitted interaction tide, history and issue cutoffs do not change. Recompute and check scores against the published or sealed controls. No newly held-out instruments or dates here. Exclude all reserved USGS and laboratory cases. Keep the limitations on delivery time and sensor accuracy. Historical fits of velocity at two depths do not establish a change in discharge, salt transport or the operational model.

## Reproduction

Use the study guide and pinned inputs. Preserve the case clocks, station exclusions and earlier controls. Recreate intermediate arrays in separate private scratch.

## Record history

- 2026-12-29 · Registered the method and acceptance tests before looking at its results.
- 2026-12-29 · Recorded the results and the decision. No deployed settings changed.

[Evidence and original files](https://tripofisch.com/sturgeon/lab-notebook/sweep-trial-margin-20261229.html#evidence) · [Record](https://tripofisch.com/sturgeon/lab-notebook/records/sweep-trial-margin-20261229.json)
