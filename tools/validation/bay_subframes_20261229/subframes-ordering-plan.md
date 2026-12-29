# Can a different elimination order keep every shallow step without changing its equations?

After the iterative wet shoreline correction cost more than direct pressure, can we reduce the arithmetic of that direct solve instead?

## Design

Use the same 163 original shallow rows, then the identical 497-row mixed pressure comparison with two earlier controls. The matrix and physical support stay unchanged. Compare three factorizations of the same current active pressure equations. Use minimum degree for the symmetrized graph, minimum degree on the column-intersection graph, and minimum degree for the symmetrized graph without numerical row pivoting when the assembled pressure block is positive definite. All maintain a double precision residual check and original solver fallback. Record actual nonzero counts in the factors and matrix. Preserve failed inverses.

Pick the eligible mode with the smallest median elapsed time for three repeated shallow batches with rotating order. Use the earlier iteration on all wet steps and this direct mode on shallow steps. Repeat the three-way mixed comparison three times with moving order and time full crossing work including checking the solve. Reuse the direct and wet-only controls afresh. Confirm unsupported dry forcing still fails. Check the shoreline and full archived samples if the mixed original passes.

## Evidence and decision

Use the same velocity, budget, fallback, 5% relative time and numerical thresholds as the earlier shallow patch test. Retain timing evidence for all modes and any paired losses. Do not claim independent forecast skill or a production gain.

## Calendar and protection

Use the original survey, shoreline refinement and full grid exactly as archived in the previously studied mixed pressure forcing. Use only the existing 15-minute input series at rows 97 to 593 inclusive on all three grids. Keep all remaining rows out of the new score. These are historical modelled discharge inputs and synthetic tide, without an observational forecast claim. No external calls, 2025, C97, changes to earlier studies or deployment. Use a single CPU and 3 GiB on the local Proxmox guest.

## Limits

The order of factorization is an implementation choice, so this can only change the cost and numerical accuracy of the same pressure calculation. Shared compute timings and library versions can affect the ranking.
