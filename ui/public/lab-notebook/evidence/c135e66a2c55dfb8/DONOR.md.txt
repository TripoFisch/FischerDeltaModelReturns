# Does a shared transfer have a supported donor?

Register separately after the hourly pilot. In the first two 01:15 frames, even the protected kinetic solve closed each cell yet asked seven unsupported directional scalar transfers. The complete hourly cohorts are running. Those outcomes remain separate.

## Trial A. Active-set donor projection

Solve a simultaneous minimum kinetic displacement problem with a common signed face transfer. Impose these bounds in the optimization, not by clipping the result.

- No transfers to dry faces, protected fast paths, land or across the Golden Gate mask. All baselines are issued and all velocity edits refer to wet area averages.
- Preserve the sign or reduce to zero on each face whose issued absolute normal velocity exceeds 0.1 m/s, including both sides of a joined face. Bound all normal speeds by 1.01 times the larger mesh-wide original peak that hour.
- A new outward transfer from the Bay requires a positive outgoing donor limb already present in that Bay face. A transfer inland requires an existing landward donor limb on the coast. With no supported direction the common transfer must be zero. Directional concentration is the original outward-discharge-weighted donor mean.
- Forbid artificial water storage. Preserve each cell's existing instantaneous divergence, so the only external correction is the signed imbalance routed to the open ocean.
- Retain the original hourly gates. Count any newly stopped active face explicitly even where the water test passes. An inability to preserve the constraints must be reported as a failure. Check subgraph cut capacities for infeasibility wherever possible.

## Trial B. Riemann donor trace, independent of the old velocity

A turn in an issued current need not imply that its salinity or heat is unavailable. The two wet traces specify water properties even if the older carrier points the other way. Repeat with the same active-flow, stability and cell gates but with no old-velocity constraint on donors. Use the depth-weighted mean of the upstream face concentration on its wet section as a first-order donor. Do not borrow from the receiver or from another time. Test against the two endpoint values, reject any nonfinite or out-of-bound transfer, and give both sides one identical signed flux of salt and temperature proxy. Report how many directions would lack the original outgoing limb. This new experiment does not satisfy the old-limb gate by substitution.

## Trial C. Preserve explicit counterflow

On each joined edge with existing opposing donor streams, choose the closest pair of nonnegative directional quantities to the issued outgoing streams at fixed common net water transfer, weighted by the local depth-path resistance. Preserve direction support. For a missing stream its contribution is fixed to zero. This quadratic projection supplies one shared gross as well as net transport on the two sides. Apply it to Trial A only where solvable. Check net equality, sign, scalar support and whether the gross exchange changes from either parent. This does not guarantee that the inferred gross has a realizable local velocity profile.

## Readout

Use all frames of both releases with earlier support and extension split. Report every failed time through the denominator, maximum numerical residual, number of unsupported donor events, active sign changes and stoppages, peak ratio, gate and fast-path edits, paired gross transport, and bounded temperature and salinity flux proxies. An inability to fulfill any original condition is not repaired by declaring another interpretation equivalent. No velocity or skill promotion.
