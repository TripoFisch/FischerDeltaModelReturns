# Can an hourly forecast catch more reversals where the direct estimate never warns?

[Sturgeon lab notebook](https://tripofisch.com/sturgeon/lab-notebook/paired-survey-capacity-20261229.html) · Bay-Delta water pathways · 2026-12-29 · completed

Recent measurements gave all five previously silent sites a chance to warn. Ranking the direct velocity contrast still performed better in the earlier Bay sample.

## Question

Five new instruments would never get an alert under the direct budget. Is the local recorded frequency a better way to set the comparison?

## Method

Set an hourly count for each launch by rounding the prelaunch hourly frequency times 336 to nearest integer. Compare the strongest signed path probabilities, a constant offset for one hour and an interaction path against the direct estimate ranked by its weakest layer speed over the best consecutive pair of readings. Take the strongest direction, negative on ties, earliest first. Keep the same historical count for every method and disclose any slot with zero probability or a missing hour.

## Measured

Use the same primary sustained hourly event and 2 cm/s threshold. Compare average station Brier errors and all matched signed hits and false alarms separately in the Bay and elsewhere. Require no loss in either count compared to the direct point rule at matched budget in either group, no campaign with fewer correct warnings, probability error lower than the historical frequency with no site loss over 5%, and retention under each campaign omission. Keep five-day and day-14 scores separate. Treat any material deficit in warning count as a comparison failure. Require at least 80% full hours in history and in targets and 1,000 complete ten-reading paths. Apply to earlier 30 and later nine separately. Compare with the point ranking at this common count. A higher warning count by itself cannot count as an improvement.

## Results

The five silent sites received between three and nine potential warnings each. The six new outside sites together had 55 alerts. The direct velocity ranking gave 12 correct, the path ranking 10 and the hourly mean offset 11.

For the new Bay sites direct and path rankings tied at 47 of 87. For the earlier Bay sites direct ranking found 208 of 386, compared with 198 for paths, 205 for fixed offsets and 201 for interaction paths. Those earlier sites had 314 observed events.

The earlier non-Bay path and direct methods both found 270 events but usable warnings differed by one because of incomplete hours. The path approach gained five hits around New York and lost nine in the 2015 Puget group. Its count comparison failed.

## Physics

Ranking by the weaker of the two sustained layer speeds identifies the closest near misses even when a hard threshold produces zero calls.

## Prediction

A historical frequency sets a transparent testing allowance. The experiment did not measure the operational cost of one missed reversal or one extra alarm.

## Decision

Keep the historical allowance as a control. Reject a general move to ranking only by path probability.

## Limitations

Development study at the 30 previously opened NOAA deployments from the earlier uncertainty work and nine in this study. Use the earlier 30 as a separate transfer check. Reconstruct inputs only from the first 28 days, with no observed verification time controlling a forecast. Keep the same nominal six-minute grid, sustained two-reading event and support as the hourly study. Report exclusions. No new survey retrieval or reserved tests. The records are short and correlated. No deployment.

## Reproduction

Use the study guide and pinned inputs. Preserve the case clocks, station exclusions and earlier controls. Recreate intermediate arrays in separate private scratch.

## Record history

- 2026-12-29 · Registered the method and acceptance tests before looking at its results.
- 2026-12-29 · Recorded the results and the decision. No deployed settings changed.

[Evidence and original files](https://tripofisch.com/sturgeon/lab-notebook/paired-survey-capacity-20261229.html#evidence) · [Record](https://tripofisch.com/sturgeon/lab-notebook/records/paired-survey-capacity-20261229.json)
