# Conservative P2 coastal joins: two candidates rejected by an independent local bound

[Sturgeon lab notebook](https://tripofisch.com/sturgeon/lab-notebook/coastal-join-hard-constraints-20261205.html) · Bay and coastal interfaces · 2026-12-05 · completed

Both constrained P2 candidates pass the 16-point development screen but fail the full hourly construction. Independent local gradient bounds exceed the unchanged factor-of-two engineering limit, even after replacing the legacy correction with raw ocean fields. Neither candidate is deployed or scored against radar or dye.

## Question

Can exact conservative seam moments be imposed through a globally constrained P2 transport field while retaining original speed, gradient and tangent-jump limits?

## Method

Declare the existing-control and raw-base candidates separately before their outcomes. Preserve source fields, geometry, actual water depth and the original control-reference limits. Fit no parameter to observations.

Use the curl of a quadratic (P2) streamfunction to give continuous normal transport, exact zeroth and first join moments, zero added shore flow and zero added divergence. Minimize correction energy subject to hard convex limits and continuous spatial checks.

Require the original 16 cases in float64 and decoded hi/lo precision, plus an independent Cartesian audit, before constructing 337 hourly endpoints. Require every endpoint to be resolved before the 336 intervals. AlmostSolved statuses remain rejected.

Independently relax the failed local triangle to its two edge-moment constraints and zero divergence, then solve the remaining one-variable minimax vertex-gradient problem. Preserve failure receipts and byte comparisons after serialization-only retries.

## Measured

Complete hourly solver-status tables for both candidates; development speed, gradient, tangent-jump and exact-flux checks in both precisions.

Independent necessary gradient bounds, dual-certificate arithmetic, physical location and source traces, coefficient-byte parity after retries, and offline evidence reproduction.

## Results

Both 16-case development screens pass independent spatial checks. For the control-base full hourly cohort, 224 solutions are admissible without constraints, 76 are Solved, 36 are rejected AlmostSolved and one is PrimalInfeasible. For the raw replacement, the counts are 254, 58, 24 and one. Each cohort contains 337 endpoints.

At hour 268 in triangle 1996, the independent necessary gradient ratio is 2.5826221543 for the control base and 2.4491186307 for the raw replacement, above the unchanged 2.0 limit. The local calculation relaxes global sharing, speed and tangent constraints; imposing those cannot rescue the same P2 family.

The affected triangle lies on the northwestern offshore mesh boundary, at approximate longitude −122.945420 and latitude 38.026873, rather than at the Golden Gate throat. The evidence retains both fixed join traces, actual vertex depths of 7.83–14.32 m and a longest edge of 1,199 m.

Neither candidate proceeded to full fractional-time checks, radar scoring, native integration or candidate dye replay. Neither demonstrates a prediction improvement.

The two-part public bundle is 11.04 MB, with each archive below 8 MB. Offline reproduction verifies 825 payload hashes, both complete hourly status tables and both local-bound and dual calculations. Other large conic systems remain on compute with their hashes.

## Physics

The added transport is conservative by construction, but both P2 candidates fail the retained gradient screen. Zero added divergence preserves baseline continuity errors; it does not close the absolute water budget. The factor-of-two limit is an engineering safeguard, not a natural law.

## Prediction

No candidate observational or dye stage was admitted. Development dates were already exposed and do not establish independent forecast skill.

## Decision

Reject both P2 candidates. Test a separately frozen cubic Bernstein representation with the same physical gates; preserve these negatives and deploy neither P2 candidate.

## Limitations

A floating-point necessary local bound with an active-subgradient check supports incompatibility of this representation and screen. It does not prove that the real ocean flow is impossible.

The complete 1,345-time screen was not reached. Only the 337 hourly endpoint construction tasks per candidate completed.

The control-base full result initially failed JSON serialization on a nonfinite infeasible-solver objective. Exact replay recovered the missing status with bit-identical arrays. Raw development serialization failed on a NumPy boolean; its retry preserved all 12 coefficient arrays. Both errors remain recorded; the proposed control-base full repeat was not performed.

Public evidence reproduces the decisive rejection without duplicating the complete source-field archive. Its exact SHA-256 and the compute-retained inventory are provided.

## Reproduction

Download manifest.json and both p2-rejection-evidence archives. Extract them into one empty directory, copy the manifest there, and run python source/reproduce.py . with NumPy and SciPy installed. Neither network access nor the optimizer is needed.

## Record history

- 2026-12-05 · Completed both declared development screens and full hourly construction cohorts, independently reproduced the decisive local rejections and preserved all operational failures. No candidate radar or dye stage was admitted, and production physics was unchanged.

[Evidence and original files](https://tripofisch.com/sturgeon/lab-notebook/coastal-join-hard-constraints-20261205.html#evidence) · [Record](https://tripofisch.com/sturgeon/lab-notebook/records/coastal-join-hard-constraints-20261205.json)
