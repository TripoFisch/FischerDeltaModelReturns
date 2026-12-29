# Can adjacent gauges predict corrections for a site they never observe?

[Sturgeon lab notebook](https://tripofisch.com/sturgeon/lab-notebook/delta-meter-proximity-20261229.html) · Bay-Delta water pathways · 2026-12-29 · completed

The closest water path did not reliably predict the error at another meter.

## Question

Directly correcting a local observation point cannot benefit a site with no history. Are the errors shared along waterways?

## Method

Compute water-path distances from native channel lengths and mapped station fractions. Correct only the eight excluded locations using departures of the nearest eligible station from its own forecast. Alternatives use a weighted three-neighbor median and a concentration-scaled offset. Compare connected-path and straight-line neighbors if georeferencing supports both. Include a strict zero control and a separately assisted upper reference, keeping all station inputs outside the eight excluded meters. Predict whole and 7 day fades. Record nearest connections, initial mismatches and all losses. No channel alterations.

## Measured

Verify a last-sample reconstruction against the existing hold. Compare by equal station-start RMSE and relative changes, MAE, bias and lost support. Require more wins against persistence, lower mean and median individual changes over the prior solver and across both weeks, no more than 5% deterioration in any supported station band, no fewer matched full-period DSM2 wins, pre-issue-only observations and out-of-window transfer before recommending use. Require at least 24 measurements for scoring. Report the legacy solver and all holds unchanged. A point estimate cannot replace a hydraulic concentration or feed the transported tracer. Investigate aggregate gains that fail the station rule as research only.

## Results

At eight omitted gauges over six starts the solver averaged 818.7 µS/cm and won 23 of 48 against holding. The seven-day nearest path method gave 818.8 with 28 wins. Straight-line distance gave 776.4 and also won 28. Using each site's own earlier readings for an explicitly assisted control gave about 722.5 and 29 wins.

On the matched five-site QUAL comparison the two spatial methods each won 12 of 15, averaging about 638.8 and 609.6 µS/cm respectively against 616.2. A permanent nearest straight-line shift averaged 760.0 at the excluded sites but cost 14 whole-run losses above 5%.

## Physics

Shortest distance can cross a dry barrier. Network distance can miss reversing tides and inlet storage. Neither encodes the source of an error.

## Prediction

Increased win counts can coexist with higher mean error. The donor controls do not establish that a correction travels with the water.

## Decision

Reject direct transfer by proximity. Preserve donor identities and aligned locations for review.

## Limitations

Exclusions apply to the correction. Other stations can already inform the initial solver.

Six reused 2026 starts from August 19 to November 19. CDEC timestamps in the original snapshots and the existing paired panels. No assessment of actual reporting delay. Use each meter only in the meter-specific trials, identify the eight previously excluded sites separately as assisted and report the score on unchanged exclusions. No access to protected challenge cases. QUAL supported at three issues and five better matched or seven nominal locations in historical replay only. No correction for multiple comparisons. All trials are developmental.

## Reproduction

Use the study guide and pinned inputs. Preserve the case clocks, station exclusions and earlier controls. Recreate intermediate arrays in separate private scratch.

## Record history

- 2026-12-29 · Registered the method and acceptance tests before looking at its results.
- 2026-12-29 · Recorded the results and the decision. No deployed settings changed.

[Evidence and original files](https://tripofisch.com/sturgeon/lab-notebook/delta-meter-proximity-20261229.html#evidence) · [Record](https://tripofisch.com/sturgeon/lab-notebook/records/delta-meter-proximity-20261229.json)
