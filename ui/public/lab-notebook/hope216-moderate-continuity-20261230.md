# What if the invisible contour is inferred jointly across the whole shelf?

[Sturgeon lab notebook](https://tripofisch.com/sturgeon/lab-notebook/hope216-moderate-continuity-20261230.html) · Bay-Delta water pathways · 2026-12-30 · completed

Connected optical thresholds reduced historical shoreline errors. Extra smoothing brought little further improvement.

## Question

Will minimizing fragmented shorelines recover a contiguous, monotone margin without inventing a surveyed channel elevation?

## Method

Use the earlier 39 scene training set with each whole year omitted. For an image pixel p and a proposed wetting threshold, count false wet plus false dry predictions on training observations. Surface choice means minimizing that empirical mismatch cost, with ties preferring the nearest threshold to the mapped shelf. Place the new observation by whether its measured stage is above the chosen threshold. A broad river surface need not become wet at one single elevation for every subregion.

Equivalently for a proposed water level H, constrain the threshold to force a wet classification at H, or separately constrain it to be dry. Use the additional errors required by each choice as unary costs. Link adjacent shelf pixels through shared faces only. Penalize unlike states by half the cost of one mistaken date per unsplit shared face. Compare one-quarter and one as fixed weight sensitivities. Separate the two independently mapped sides as a no-edge alternative. The penalty regularizes spatial continuity, not hydraulic exchange. Compare a zero-penalty pixel fit. Test translation and order invariance, exact enumeration on small examples, no crossing a masked bank and monotone wetting with rising stage.

Compare partial placement, route-limited placement and the upper continuation at the highest ordinary channel stage. Keep the original estimates outside the shelf. Test an alternate map allowing unconnected water only on a mapped wetland or permanent water polygon to check isolated measured water separately. Do not create or infer a new exchange pathway.

## Measured

Use the preceding allocation criteria, including no high-flow loss, both optical labels, six moderate dates and removing the strongest date. Any winner must also reduce pooled error against the earlier two-compartment routed placement. Preserve every arm. A purely visual smoother is not evidence for adding channel flow.

## Results

On 249,367 primary observations, the half-unit contact solution missed 22,497 instead of 24,739 for the older switch and 35,059 for connected elevation.

Alternate-label mistakes fell from 21,454 for the switch to 19,867 on 211,295 observations. Moderate primary errors fell from 6,815 to 6,055 and high-flow errors from 7,077 to 6,780.

The zero-penalty alternative gave 22,500 primary and 19,843 alternate mistakes. All 72 small graph cases matched exact enumeration of the 64 possible states.

## Physics

Thresholds can represent a gradual visible shoreline on a level mapped shelf. Neighbor agreement regularizes a label field without specifying a water flux.

## Prediction

The study uses observed conditions or field sections to test a mechanism. It does not measure an issued forecast or performance against a competitor.

## Decision

Freeze the half-unit and zero-penalty variants for later images. Do not modify exchange, channel geometry or available water.

## Limitations

Wetting thresholds are censored by missing imagery and correlated labels. A spatial regularizer can favor a smooth but wrong shoreline. Disconnected observed water can have unmodeled origins. No depth, flow, tracer or forecast change.

Closely spaced pixels share water and atmospheric errors. Three fewer primary errors cannot establish the value of regularization.

## Reproduction

Use the Woodland archive and earlier Woodland inputs described in the field guide. Keep raw observations outside the source tree. Pin the input versions and use the listed Python environment.

From the repository root run python -B tools/validation/hope216_moderate_20261230/verify216.py STUDY_CACHE EARLIER_ROOT MODERATE_CACHE with network access disabled. The verifier replays the unchanged controls and checks all study results.

## Record history

- 2026-12-30 · Registered 2026-12-30T16:39:08.608395+00:00 before examining new evidence.
- 2026-12-30 · Completed 2026-12-30T16:57:25.398833+00:00. The common offline replay verified the source and results against preserved inputs. No operational change.

[Evidence and original files](https://tripofisch.com/sturgeon/lab-notebook/hope216-moderate-continuity-20261230.html#evidence) · [Record](https://tripofisch.com/sturgeon/lab-notebook/records/hope216-moderate-continuity-20261230.json)
