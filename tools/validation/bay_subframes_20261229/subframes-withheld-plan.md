# Do restored section budgets also recover the intermediate Bay currents?

On the original grid, how close is the extra flux field to an actual intermediate pressure solution?

## Design

Use all existing archived 15-minute solutions between rows 97 and 593 on the original grid as the same-model reference. Restrict the source frames for each comparison to one- and four-hour spacing. Hold the omitted velocities and stages back from the correction. Include every wet reference triangle fitted to the same safe graph. Compare separately against the exact atmospheric and tidal mode fields sampled on the original time grid as an alternative available from the prescribed synthetic forcing.

Use centroid velocity at matched times. Compare the linear snapshot velocity and transport, both graph corrections, and a tide-aware alternative that retains the time-varying synthetic ambient current while interpolating just the pressure corrections. For the last method, calculate the new contact residual relative to the changing known ambient flux. Also test an exact superposition with a quarter-hour pressure recomputation at a small fixed subset of times to confirm reference identities if feasible. Include launch cells and one-ring neighbours separately from the wider Bay.

## Evidence and decision

Require lower velocity RMS on original and neighbourhood samples than both linear baselines at each spacing, no appreciable worsening in the 99th percentile or peak, strict local conservation and no excess cost over a direct solution. Track physical inconsistencies. A high velocity match on its own cannot pass the gate.

## Calendar and protection

Use the original survey, shoreline refinement and full grid exactly as archived in the previously studied mixed pressure forcing. Use only the existing 15-minute input series at rows 97 to 593 inclusive on all three grids. Keep all remaining rows out of the new score. These are historical modelled discharge inputs and synthetic tide, without an observational forecast claim. No external calls, 2025, C97, changes to earlier studies or deployment. Use a single CPU and 3 GiB on the local Proxmox guest.

## Limits

The withheld samples come from the same numerical pressure model. Improving a temporal interpolation is not an observed skill gain.
