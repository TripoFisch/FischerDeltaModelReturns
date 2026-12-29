# Can a tide-aware nonzero storage response generalize beyond Freeport?

[Sturgeon lab notebook](https://tripofisch.com/sturgeon/lab-notebook/survey-identity-pressure-20261229.html) · Field survey identity · 2026-12-29 · completed

Only Freeport qualifies for the reverse-flow gate and the unconditional alternative harms inland stations.

## Question

A tidal river can maintain nonzero area at slack flow. Applying a zero-flow extension everywhere could harm upland rivers. Can a mechanism gate detect its appropriate domain using prior records only?

## Method

Apply the signed asinh and tidal closures only to stations with at least three distinct training visits containing reverse discharge and single-channel surveys. Require 16 distinct visits and eight positive training measurements before fit. Preserve the original law elsewhere. Compare area and depth over all later single-channel positive records, per station and per visit. Compare against forced application at all supported stations as a negative control. Test both pure signed response and signed response with four harmonic constituents. Every reversal and count threshold uses only the applicable training period.

## Measured

Require broad non-regression outside the gate, repeated reverse-flow support inside it and clear gains in positive and reverse data at every qualifying station. A gate activating at a single site has no proven geographic portability. No operational correction.

## Results

Outside the training-based gate the signed and tidal predictions match the existing estimate exactly. Only Freeport reaches three distinct earlier reverse visits, and no later reverse visits can test it.

Forcing tidal terms wherever supported gives area log errors of 0.3353 and 0.4193 versus 0.2969 and 0.3617 for the existing law. The forced signed alternative gives 0.3563 and 0.3964.

## Physics

Residual water at zero flow is reasonable in tidal channels. Sparse reverse-flow sampling prevents an independent test of the activation rule.

## Prediction

The gate lacks geographic replication and the forced alternatives regress on both years.

## Decision

Reject broad deployment and require repeated independent reverse and stage observations.

## Limitations

Sturgeon 2.1.3 research using the existing 2017–24 field-channel archive only. All of these dates were already used in prior channel-shape experiments. They are development and diagnostic evidence, even with a chronological fit. No new requests, 2025 rows, protected evaluations, production edits or forecast claims. The field visit time is separate from archive revision or publication time. Later location or channel metadata may describe an outcome but must not enter a predictive estimate.

The numerical tests are isolated research only. No production change. Shape comparisons condition on observed discharge and cannot measure an issued forecast.

## Reproduction

Use an isolated workspace and restore the separately archived 2017–24 survey responses. Follow the offline instructions, then run python -B verify_identity.py all with the separate acquisition cache. Without that cache the source links, results and original public-file checksums remain available.

## Record history

- 2026-12-29 · Registered the comparison before evaluation.
- 2026-12-29 · Completed the registered checks and saved the comparisons and research decision. No operational change.

[Evidence and original files](https://tripofisch.com/sturgeon/lab-notebook/survey-identity-pressure-20261229.html#evidence) · [Record](https://tripofisch.com/sturgeon/lab-notebook/records/survey-identity-pressure-20261229.json)
