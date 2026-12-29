# Can a different elimination order keep every shallow step without changing its equations?

[Sturgeon lab notebook](https://tripofisch.com/sturgeon/lab-notebook/subframes-ordering-20261229.html) · Hydraulics between archived forecast times · 2026-12-29 · completed

Changing elimination order reduced the number of stored matrix entries in two variants. No selected variant beat the earlier pressure iteration on mixed frames.

## Question

After the iterative wet shoreline correction cost more than direct pressure, can we reduce the arithmetic of that direct solve instead?

## Method

Use the same 163 original shallow rows, then the identical 497-row mixed pressure comparison with two earlier controls. The matrix and physical support stay unchanged. Compare three factorizations of the same current active pressure equations. Use minimum degree for the symmetrized graph, minimum degree on the column-intersection graph, and minimum degree for the symmetrized graph without numerical row pivoting when the assembled pressure block is positive definite. All maintain a double precision residual check and original solver fallback. Record actual nonzero counts in the factors and matrix. Preserve failed inverses.

Pick the eligible mode with the smallest median elapsed time for three repeated shallow batches with rotating order. Use the earlier iteration on all wet steps and this direct mode on shallow steps. Repeat the three-way mixed comparison three times with moving order and time full crossing work including checking the solve. Reuse the direct and wet-only controls afresh. Confirm unsupported dry forcing still fails. Check the shoreline and full archived samples if the mixed original passes.

## Measured

Use the same velocity, budget, fallback, 5% relative time and numerical thresholds as the earlier shallow patch test. Retain timing evidence for all modes and any paired losses. Do not claim independent forecast skill or a production gain.

## Results

All three variants factored the 163 dynamic shallow matrices without a fallback. With row pivoting, symmetric minimum degree used 24.81 million factor entries in total and column-intersection minimum degree used 33.66 million. The symmetric option without row pivoting used 24.77 million.

Despite the larger factors, the column-intersection option had the shortest median time among the three new shallow variants. In the 497-frame test its median was 16.50 s against 15.86 s for the wet-only comparator and 18.48 s for full direct pressure. It lost all three paired comparisons with the wet-only method.

The largest velocity difference stayed below 3 × 10⁻⁸ m/s. There were no extra strict misses or release failures. The baseline wall times varied substantially on the shared compute guest.

## Physics

The governing equations, wet subsets and fixed ocean nodes did not change. Minimizing matrix storage did not establish a wall-time gain.

## Prediction

The test is confined to an isolated crossing calculation. Machine load matters. No field skill or end-to-end forecast claim follows.

## Decision

Reject a new factorization policy on these timings. The original mixed gate did not pass, so the expensive finer-mesh repetitions were not run.

## Limitations

The order of factorization is an implementation choice, so this can only change the cost and numerical accuracy of the same pressure calculation. Shared compute timings and library versions can affect the ranking.

A station hindcast cannot authorize an operational change. No deployment.

## Reproduction

Run quickcheck.py for the compact numerical audit, then use the linked replay guide for the complete computation. The input index records the archived forcing, solver and survey identities.

## Record history

- 2026-12-29 · Registered hypotheses, calendar and acceptance rules before the calculation.
- 2026-12-29 · Reject a new factorization policy on these timings. The original mixed gate did not pass, so the expensive finer-mesh repetitions were not run.

[Evidence and original files](https://tripofisch.com/sturgeon/lab-notebook/subframes-ordering-20261229.html#evidence) · [Record](https://tripofisch.com/sturgeon/lab-notebook/records/subframes-ordering-20261229.json)
