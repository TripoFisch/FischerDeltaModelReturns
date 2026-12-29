# Does a true support-proportional salt redistribution protect distant low-salt branches?

[Sturgeon lab notebook](https://tripofisch.com/sturgeon/lab-notebook/delta-cloud-proportional-20261229.html) · Bay-Delta water pathways · 2026-12-29 · completed

A balanced initial salt ledger can still move salt between the wrong places.

## Question

The earlier neutral control applies a constant offset inside a thresholded footprint. That can shift even almost unsupported cells.

## Method

Implement a weighted-offset redistribution that enforces the inventory constraint relative to the existing guarded start. Compare proportional weight, proportional to local salt and weight, and scaling positive and negative contributions separately. Verify exact nonnegativity and all budget entries.

## Measured

Use the existing six-case screen. Require finite nonnegative salt and relative transport residual under 1e-6. At least 24 matched readings per station and window. No loss above 5% in any of seven conductivity windows. Do not reduce wins over holding the last value overall or among excluded gauges. Average and median relative RMSE must not worsen overall or in week two. Check DSM2 QUAL on the three common dates at the seven nominal locations and five better matched ones, full duration and first five days. Do not recommend a physical change at the expense of any full-period win count. No hydraulic changes allowed in a salt-only trial. Follow favorable comparisons with an independent check and stress on starting data. No automatic live activation. The 17 recovered November sites and both mapped locations of two extra marsh sites are additional vetoes. Report any entry exceeding 5%.

## Results

Across the nine tested projections every candidate failed. Neutralizing the broad graph in proportion to its support raised mean error to 450.15 µS/cm and left 687 failed windows. Weighting by local salt instead reached 409.43 with 149 failures.

Scaling positive and negative changes against each other reached 420.70 with 133 failures on that graph. On the short graph the paired method failed 18 times against twelve with the unbalanced but explicitly booked update.

The offset root was checked to 1 × 10⁻¹⁰ of initial inventory in the proportional projection. Its small numerical error cannot explain the large geographic losses.

## Physics

Mass balance does not determine which two areas can exchange water on the prior tide.

## Prediction

Even the most restrained balance does not pass the individual-station checks.

## Decision

Withhold all nine. Use separate local balances or record an independently supported initial increment.

## Limitations

Repeated development replays with historical forcing. DSM2 QUAL covers only three shared dates. Five better aligned locations and a wider set of seven are shown separately. The two additional marsh gauges carry no direct DSM2 result here. Public forecast skill remains untested.

Historical development dates. The prior network gain and severe local reversals have been seen. No special exceptions for a named station. No prospective or operational match and no use of protected observations.

## Reproduction

Use the study guide and pinned inputs. Preserve the case clocks, station exclusions and earlier controls. Recreate intermediate arrays in separate private scratch.

## Record history

- 2026-12-29 · Registered the method and acceptance tests before looking at its results.
- 2026-12-29 · Recorded the results and the decision. No deployed settings changed.

[Evidence and original files](https://tripofisch.com/sturgeon/lab-notebook/delta-cloud-proportional-20261229.html#evidence) · [Record](https://tripofisch.com/sturgeon/lab-notebook/records/delta-cloud-proportional-20261229.json)
