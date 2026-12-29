# What moves through a tidal opening between two stored times?

The discharge at a stored time can be right and still give an error between snapshots. Both depth and speed change with the tide. Multiplying two separately interpolated quantities creates an extra term in the water budget. This experiment quantifies that term and tests a transport correction which preserves the flow through each opening while keeping the local current continuous.

**Decision.** The continuous streamfunction correction passes these numerical cuts. The true discharge history between widely spaced frames remains a separate question. We have no field score or operational recommendation from this exercise.

## What this checks

The [source geometry and forcing](../bay_passage_20261229/README.md) retain 25 prior contacts plus six test openings on DWR branches 442, 464 and 528. The flow comes from an earlier Sturgeon run. The [mixed tide tests](../bay_impedance_20261229/README.md) add a synthetic tide and changing atmospheric pressure on three survey-derived grids. Original and refined runs have different sampling intervals. The larger errors below belong to those combined scenarios. They cannot establish a grid effect. We make no annual extrapolation.

We sample water at a quarter, half and three quarters of each stored interval. The target is discharge interpolated **linearly between the two endpoints**. The table counts violations of the previous numerical budget, 0.01 m³/s plus two parts per million of the target magnitude. The 25 older contacts and six experimental openings are counted separately.

| Scenario | Gap | Checks at old contacts | Linear velocity misses | Checks at six test openings | Linear velocity misses | Discharge blend misses, all 31 |
|---|---:|---:|---:|---:|---:|---:|
| Mild tide, original | 15 min | 7,200 | 831 | 1,728 | 302 | 0 |
| Mixed tide, original | 15 min | 37,875 | 7,664 | 9,090 | 2,882 | 0 |
| Mixed tide, shoreline refinement | 1 h | 9,450 | 5,682 | 2,268 | 1,967 | 0 |
| Mixed tide, full mesh | 4 h | 2,325 | 2,020 | 558 | 549 | 0 |

For the 505 mixed-tide intervals on the original grid, the absolute volume discrepancy across the six test openings was about 41,675 m³. The signed interpolation contribution alone was +20,957 m³ into the Bay. This sum concerns a difference between two interpolation rules. It is neither a measured water loss nor an estimate of long-term delta outflow. [The budget record](volume.json) keeps each contact’s net and absolute accumulation, including the held-speed and vertex-weighting controls.

## Reversal timing matters at individual points

Even if the section flux is correct, different points in a sloping section can reverse at different times under local transport interpolation. For this experiment only, a single channel handoff should reverse together across the mapped opening. The table gives the **largest absolute difference in seconds** from the time at which the linear target reaches zero.

| Scenario | Reversals | Blend speed | Blend local transport | Common reversal with corrected transport |
|---|---:|---:|---:|---:|
| Mild, 15 min | 23 | 1.282 | 0.127 | 0.0010 |
| Mixed, 15 min | 123 | 6.726 | 0.398 | 0.0032 |
| Mixed, 1 h | 120 | 101.690 | 7.129 | 0.0042 |
| Mixed, 4 h | 120 | 1,685.692 | 104.630 | 0.0065 |

The proposed correction first interpolates local transport. A small extra normal transport restores the common reversal. Its edge integral is zero. A cubic streamfunction split at each triangle centroid supplies that change through its rotated gradient. The streamfunction and its gradient agree over shared boundaries. This prevents the current jumps of up to 0.134 m/s seen with a separate time weight in just the opening triangle. The correction preserves the earlier flux at untouched edges, and its added transport has zero divergence to numerical precision. The simpler continuous polynomial gave nonzero divergence and a purely local quadratic adjustment produced tangential jumps. See [the local construction](local_lift.py) and [all edge and timing checks](traces.json). The scope is the added correction. It does not prove that the underlying Bay field is divergence free.

## Five minutes of particle travel

There were 4,572 nominal starting positions. At 24 window boundaries the required earlier or later snapshot was missing. The remaining 4,548 launches cover forward entry and backward reconstruction at all six openings. Each path stopped at the first side crossed or after 300 seconds. On the corrected field with the [registered numerical setback](../bay_impedance_20261229/launch.py), none turned the wrong way before the discharge reversed, and all 20 returns through the source face happened after a reversal. Halving the integration step from 0.5 to 0.25 s changed no exit type.

The earlier minimum setback kept one wrong initial sign, yet its motion had recovered by the first one-second sample. The other time interpolators likewise passed many path tests despite measurable flux errors. This experiment establishes discrete consistency at a handoff, with no evidence yet for improved field trajectories, a fish response or a solute forecast. See [the complete trace record](travel.json), [the registered travel test](crossclock-travel-plan.md) and [the replay guide](reproduce.md).

[The runner interface](../../../python/fdmr_plugins/fvcom/flux.py) defines the separate edge averages. The mesh tracer can also use [an optional streamfunction](../../../crates/fdmr-compute/src/mesh/transport.rs). We did not establish which archive products carry that field. These trial carriers and release-budget checks do not establish a defect in a specific deployed day.
