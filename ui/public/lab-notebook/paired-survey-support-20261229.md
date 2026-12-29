# Do the new profile results depend on instrument heading or outer bins?

[Sturgeon lab notebook](https://tripofisch.com/sturgeon/lab-notebook/paired-survey-support-20261229.html) · Bay-Delta water pathways · 2026-12-29 · completed

The average advantage held when we rotated the heading or removed outer bins. A few stations still lost to the local event frequency.

## Question

Can the same uncertainty method survive a different definition of the water being sampled?

## Method

Refit the full history and seven-day calibration on headings ten degrees to either side. Repeat after removing one extra bin at each end for sites with at least seven bins. Use the 2 cm/s test, the same paired error distribution and identical minute grid in each view. Score primary and modified support on their common valid target mask.

## Measured

Require lower signed probability error than the past rate and deterministic estimate in both geographic groups on every eligible support. Require at least 80% interval coverage by group and support. Keep any missing view and station losses visible. No interpretation of these perturbations as physical calibration limits.

## Results

At minus and plus ten degrees, Bay errors were 0.039944 and 0.042743 versus 0.048423 and 0.053213 from the corresponding histories. The other six stations averaged 0.018566 and 0.020570 versus 0.019474 and 0.022724.

Six stations had enough bins for the narrower column. The Bay mean fell from 0.038269 for its new historical rate to 0.032758. The other eligible sites went from 0.021602 to 0.019812. Removing the outer bins also changed the event being forecast.

All modified views beat direct signed calls in both groups. Marginal coverage averaged at least 90.9% in every group and view. At the Charles River entrance the negative rotation increased error by 1.45% against the matching history.

## Physics

A change of axis projects transverse currents onto the channel direction. Removing outer bins reduces the depth separation of the two sampled layers.

## Prediction

These checks support a group-level probability comparison. They cannot determine the correct heading, drift or true cross-sectional speed.

## Decision

Report support and coverage with probability scores. Exclude the three short profiles only from the inner-bin comparison.

## Limitations

Use only raw weekly records for 28 historical days before each launch, the deployment metadata and tide times computed from the clock. Predict every minute in the next 14 days and save the predictions and their digests before requesting any target week. No later reading enters a fit. This is a replay with a historical instrument survey, not a contemporary issued forecast. There is no comparable DSM2 profile or USGS transverse channel here. Do not use previously opened profile sites or the reserved UWA or USGS periods. Use previously unseen instruments only. Sensor heading and depth-bin filters change the measurement support but give no independent calibration of sensor drift.

## Reproduction

Use the study guide and pinned inputs. Preserve the case clocks, station exclusions and earlier controls. Recreate intermediate arrays in separate private scratch.

## Record history

- 2026-12-29 · Registered the method and acceptance tests before looking at its results.
- 2026-12-29 · Recorded the results and the decision. No deployed settings changed.

[Evidence and original files](https://tripofisch.com/sturgeon/lab-notebook/paired-survey-support-20261229.html#evidence) · [Record](https://tripofisch.com/sturgeon/lab-notebook/records/paired-survey-support-20261229.json)
