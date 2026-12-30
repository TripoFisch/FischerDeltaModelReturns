# One pressure field, two storage accounts

Use the [stage-dependent pressure mode](tidal.md) over the whole wetted corridor. Assign water within half the archived 79.4 m channel width to the branch. Assign the rest to an explicit subvolume of the existing reservoir. Keep each cell once. Retain the same pressure and current over the entire corridor. Compute each part's change in wet volume separately and supply each from the two ends using its own mean pressure potential.

Subtract the margin from the existing pool volume and debit its filling and draining from the two pool openings. Keep the other five openings and any direct pool inputs unchanged. An initial audit guessed the direct-flow column by position and produced an apparent 29.48 m³ step residual. The archive maps inputs by type and target. Checking both shows no direct input to this pool. The original residual peaks at 3.991 m³. The partition changes it by less than 8e-9 m³. The local combined water balance closes within 4.4e-15 relative. This bookkeeping preserves the existing opening budgets. A full hydraulic solve must still reconcile the changed channel flux with the surrounding branches.

| Lateral cap | Gross 216 | Gross 219 | Lowest channel sign agreement | Peak margin share of pool |
|---|---:|---:|---:|---:|
| 40 m | 72.0–73.5% | 74.9–76.1% | 99.1% | 0.02% |
| 100 m | 81.2–83.3% | 83.2–84.9% | 99.1% | 0.81% |
| 200 m | 85.7–88.2% | 87.3–89.4% | 98.7% | 2.92% |

The channel retains 97.5–97.6% of original mean volume and 95.9–96.7% of its gross storage change. Both wider cases pass the predeclared internal screens in every period. At 200 m the residual pool openings retain at least 84.5% of gross exchange and 95.6% of directions up to rounding. At 100 m they retain at least 94.4% and 98.3%. The narrower case fails on gross channel volume.

Treat this as evidence to test a joint channel and reservoir calculation. Neither the nominal width nor a match to simulated water establishes a real interface. The wider result still underestimates flow and shifts more water at the pool openings. Before any production change, require a complete coupled calculation with momentum, material and station checks. See the [full budgets](joint.json) and [replication](README.md).
