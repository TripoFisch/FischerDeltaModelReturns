# Does the gauge represent its surrounding cells or only the narrow inlet?

[Sturgeon lab notebook](https://tripofisch.com/sturgeon/lab-notebook/delta-cloud-sensorcell-20261229.html) · Bay-Delta water pathways · 2026-12-29 · completed

Requiring a match between point, cell and reach is insufficient at mouths and at external flows.

## Question

An external source can enter immediately beside a station and affect a point without filling a wide channel.

## Method

Use the earlier cell, point and reach-mean series. Require overlap of the three signed discrepancies within the gauge envelope. Separately remove anchoring at terminal or external nodes with station inside the first or last half-cell, and ground unsupported nodes. No hard-coded site IDs.

## Measured

Use the existing six-case screen. Require finite nonnegative salt and relative transport residual under 1e-6. At least 24 matched readings per station and window. No loss above 5% in any of seven conductivity windows. Do not reduce wins over holding the last value overall or among excluded gauges. Average and median relative RMSE must not worsen overall or in week two. Check DSM2 QUAL on the three common dates at the seven nominal locations and five better matched ones, full duration and first five days. Do not recommend a physical change at the expense of any full-period win count. No hydraulic changes allowed in a salt-only trial. Follow favorable comparisons with an independent check and stress on starting data. No automatic live activation. The 17 recovered November sites and both mapped locations of two extra marsh sites are additional vetoes. Report any entry exceeding 5%.

## Results

Removing gauges next to external or terminal faces on the short relative graph changed mean RMS error from 426.43 to 427.69 µS/cm. Both had twelve losses above 5%. The maximum extra-marsh loss under stress did drop from 5.21% to 0.87%.

On the one-day graph keeping only the common point, cell and mean discrepancy gave 425.37 and 22 losses compared with 423.96 and 27. Maximum stressed deterioration at the additional locations was 6.18%.

## Physics

The treatment of external faces affects nearby observations. It does not distinguish separately connected waters along a reach.

## Prediction

Neither the endpoint exclusion nor spatial agreement supports release.

## Decision

Retain the actual observed location and expose unsupported water bodies.

## Limitations

Repeated development replays with historical forcing. DSM2 QUAL covers only three shared dates. Five better aligned locations and a wider set of seven are shown separately. The two additional marsh gauges carry no direct DSM2 result here. Public forecast skill remains untested.

Historical development dates. The prior network gain and severe local reversals have been seen. No special exceptions for a named station. No prospective or operational match and no use of protected observations.

## Reproduction

Use the study guide and pinned inputs. Preserve the case clocks, station exclusions and earlier controls. Recreate intermediate arrays in separate private scratch.

## Record history

- 2026-12-29 · Registered the method and acceptance tests before looking at its results.
- 2026-12-29 · Recorded the results and the decision. No deployed settings changed.

[Evidence and original files](https://tripofisch.com/sturgeon/lab-notebook/delta-cloud-sensorcell-20261229.html#evidence) · [Record](https://tripofisch.com/sturgeon/lab-notebook/records/delta-cloud-sensorcell-20261229.json)
