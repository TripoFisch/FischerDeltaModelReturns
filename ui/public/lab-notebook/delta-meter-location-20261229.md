# Does a one-endpoint sampling assumption change the inferred borrowing between sites?

[Sturgeon lab notebook](https://tripofisch.com/sturgeon/lab-notebook/delta-meter-location-20261229.html) · Bay-Delta water pathways · 2026-12-29 · completed

A location error at Emmaton mattered for geometry even though it left these estimates unchanged.

## Question

The first station-distance matrix used the Emmaton output endpoint. The existing replay samples at a distance along 495 inferred from the earlier survey. Does that alter the unassisted conclusions?

## Method

Recreate the modeled coordinates using the exact replay operator for every station, check the prior location, rerun all nearest, median and scaled methods with no further changes. Compare prediction hashes and nearest-neighbor orders and describe only the corrected set as aligned. Preserve the earlier comparison as a sensitivity.

## Measured

Verify a last-sample reconstruction against the existing hold. Compare by equal station-start RMSE and relative changes, MAE, bias and lost support. Require more wins against persistence, lower mean and median individual changes over the prior solver and across both weeks, no more than 5% deterioration in any supported station band, no fewer matched full-period DSM2 wins, pre-issue-only observations and out-of-window transfer before recommending use. Require at least 24 measurements for scoring. Report the legacy solver and all holds unchanged. A point estimate cannot replace a hydraulic concentration or feed the transported tracer. Investigate aggregate gains that fail the station rule as research only.

## Results

The initial graph placed EMM at the end of channel 495. The replay places the station at 78.761% of its length, a shift of about 356 m on the map.

Rebuilding donor relationships from the exact operator changed none of 120 case and method prediction arrays. The rerun includes both zero and exposed controls. Meter-specific station results are attached separately.

## Physics

A meaningful change in a station coordinate need not change the winning neighbor or the value of a weighted median.

## Prediction

The graph methods fail the same site checks after the independent location correction.

## Decision

Use the replay operator for all subsequent meter locations. Keep the original approximation as evidence of the sensitivity test.

## Limitations

Six reused 2026 starts from August 19 to November 19. CDEC timestamps in the original snapshots and the existing paired panels. No assessment of actual reporting delay. Use each meter only in the meter-specific trials, identify the eight previously excluded sites separately as assisted and report the score on unchanged exclusions. No access to protected challenge cases. QUAL supported at three issues and five better matched or seven nominal locations in historical replay only. No correction for multiple comparisons. All trials are developmental.

## Reproduction

Use the study guide and pinned inputs. Preserve the case clocks, station exclusions and earlier controls. Recreate intermediate arrays in separate private scratch.

## Record history

- 2026-12-29 · Registered the method and acceptance tests before looking at its results.
- 2026-12-29 · Recorded the results and the decision. No deployed settings changed.

[Evidence and original files](https://tripofisch.com/sturgeon/lab-notebook/delta-meter-location-20261229.html#evidence) · [Record](https://tripofisch.com/sturgeon/lab-notebook/records/delta-meter-location-20261229.json)
