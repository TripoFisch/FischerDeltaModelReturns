# Does preserving the link between two depths improve the forecast?

[Sturgeon lab notebook](https://tripofisch.com/sturgeon/lab-notebook/paired-survey-covariance-20261229.html) · Bay-Delta water pathways · 2026-12-29 · completed

Keeping errors at both depths together greatly reduced false estimates of opposing currents, especially outside the Bay.

## Question

Is a paired week better than equally broad error ranges with no link between the depths?

## Method

Use the exact empirical frequency of each marginal velocity exceeding each positive or negative threshold. Multiply the two separate chances of opposing directions as though the two errors were independent, keeping the same tide forecast, paired clocks and marginal distributions. Also preserve each paired error but reverse the sign of the upper-layer deviation around its median as a stress check. Compare against unmodified pairs. Report observed frequency, predicted frequency and signed probability scores at 1, 2 and 4 cm/s.

## Measured

Require the real pairs to have lower probability error than the independent and reflected controls averaged in both geographic groups at the primary 2 cm/s. Require the same direction of change at both secondary thresholds, and report all sites. No selection from the held outcomes.

## Results

The Bay recorded 259 opposing profiles. The paired method expected 223, the independent method 415 and the reflected method 547. Their probability errors were 0.040789, 0.044850 and 0.055295.

Outside the Bay, the totals were 217 observed, 265 paired, 2,253 independent and 3,252 reflected. Probability errors were 0.019895, 0.064001 and 0.125707. The Texas sites were particularly sensitive to breaking the connection.

Keeping pairs beat both alternatives at every station at 2 cm/s and in both regional means at 1 and 4 cm/s. This result refers to probability scores. The independent estimate made more correct calls but also more false calls in the Bay.

## Physics

Separating two errors from one water column permits unrealistic combinations of lower and upper speeds. The reflection stress test can also change the shape of the upper error distribution.

## Prediction

The independent control preserves both marginal distributions and isolates their dependence. It confirms the need for a joint error estimate on these records.

## Decision

Preserve paired errors in further uncertainty experiments. Do not infer a new friction or vertical mixing coefficient from the correlation.

## Limitations

Use only raw weekly records for 28 historical days before each launch, the deployment metadata and tide times computed from the clock. Predict every minute in the next 14 days and save the predictions and their digests before requesting any target week. No later reading enters a fit. This is a replay with a historical instrument survey, not a contemporary issued forecast. There is no comparable DSM2 profile or USGS transverse channel here. Do not use previously opened profile sites or the reserved UWA or USGS periods. Use previously unseen instruments only. Sensor heading and depth-bin filters change the measurement support but give no independent calibration of sensor drift.

## Reproduction

Use the study guide and pinned inputs. Preserve the case clocks, station exclusions and earlier controls. Recreate intermediate arrays in separate private scratch.

## Record history

- 2026-12-29 · Registered the method and acceptance tests before looking at its results.
- 2026-12-29 · Recorded the results and the decision. No deployed settings changed.

[Evidence and original files](https://tripofisch.com/sturgeon/lab-notebook/paired-survey-covariance-20261229.html#evidence) · [Record](https://tripofisch.com/sturgeon/lab-notebook/records/paired-survey-covariance-20261229.json)
