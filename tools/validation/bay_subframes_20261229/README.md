# When a tidal channel changes faster than the saved Bay map

Would it be enough to conserve water between the two channel flows shown at the start and end of an hour? We hid the three intervening quarter-hours of a previously simulated Delta run and checked. On six test openings, linear interpolation missed the flow direction 30 times in 2,232 comparisons. It kept all 120 reversals but put them a median 194 seconds early or late.

**The most promising solution kept every 15-minute channel flow and let water move along straight banks.** At hourly map spacing this reduced the RMS difference from the original current calculation from 0.01226 to 0.00078 m/s. We also reproduced the improvement at a finer shoreline with four-hour inputs. Pointwise direction near the openings still needs work.

The [previous timing calculation](../bay_crossclock_20261229/README.md) asked whether the local velocities agreed with a particular interpolation convention. That test still passes. It cannot establish whether the chosen time spacing resolves the signal. This study uses the original intervening flows as its reference. No independent meter reading enters these tests.

## What could we discard?

All meshes use 497 model times from rows 97 through 593 of the [archived forcing](../bay_passage_20261229/README.md). Between 248 and 465 of those remain hidden, depending on the decimation. The 31 contact flows include 25 earlier contacts and the six branch openings on DWR channels 442, 464 and 528. All three meshes use the same historical run. They have identical inputs at the six additions. Changing the mesh slightly changes some earlier contact locations and flow values. For example, the 25 older openings have a linear hourly RMS difference of 30.36 to 30.39 m³/s across the grids. These are not independent field samples.

The table gives RMS differences from the actual intervening model inputs at the six new openings, in m³/s. The time column is the spacing retained. A cubic is an ordinary spline. A monotone cubic preserves shape between neighbouring input values. The tide case fits a local trend, M2 and K1 with an endpoint constraint using the nearest eight archived records. These are reconstructions that use both ends of each interval.

| Saved time | Linear | Cubic | Monotone | Tide | Wrong linear signs |
|---|---:|---:|---:|---:|---:|
| 30 minutes | 3.87 | 2.32 | 2.40 | 2.71 | 6 |
| 1 hour | 10.56 | 6.11 | 6.43 | 7.98 | 30 |
| 2 hours | 28.61 | 19.17 | 20.89 | 21.27 | 85 |
| 4 hours | 77.54 | 66.91 | 76.14 | 61.11 | 291 |

The ordinary cubic cut the one-hour RMS difference by about 42% but added two artificial reversals. The monotone cubic added none but kept 22 direction errors. Even at the half-hour spacing no interpolator met the discharge budget. [The time ledger](alias.json) keeps both older and restored contacts, volumes and event counts. The most reliable fix available here is to keep the 31 quarter-hour discharge values.

## Carrying the correction to sea

Simply changing each opening’s flow leaves an interior source. We routed the difference between the saved endpoint blend and the 15-minute input across the connected water triangles. Each pressure correction uses an opening flux, an interior balance at every triangle and a free discharge at the open coast. The extra flow vanishes through all other boundaries. The first graph weights edges equally, while the second uses width times depth divided by centre spacing.

| Grid | Wet connected triangles retained | Total triangles | Channel edges retained | Largest hourly tangent jump, uniform | With geometry |
|---|---:|---:|---:|---:|---:|
| Original | 9,806 | 13,163 | 42 of 42 | 0.706 m/s | 0.194 m/s |
| Shoreline refinement | 15,861 | 22,144 | 68 of 68 | 0.340 m/s | 0.159 m/s |
| Full survey | 87,085 | 101,400 | 67 of 67 | 0.454 m/s | 0.096 m/s |

The graph excludes any triangle that cannot guarantee 0.10 m of water at all vertices over the prescribed forcing envelope or lacks an open-water connection. We checked the extra transport only on this fixed subset. On the large grid the earlier archive held four-hourly velocities. We regenerated 93 missing hourly snapshots with the native solver for the endpoint checks. All three [hourly ledgers](hourly.json) passed. Both graph methods also passed the release budgets against 11,532 hidden contact checks per grid at one hour and 14,415 at four hours. But the tangential velocity can jump across a shared face. The [additional flux tests](budgets.json) include the measured discontinuities and preserve the failure of the contact-only adjustment.

## Currents on the original grid

The following differences are vector root mean square differences in m/s at wet triangle centres from the withheld native pressure solution. The near-channel region includes 139 triangles incident to the contact nodes. The available tide case computes the exact synthetic background at each quarter hour and interpolates just the pressure adjustment. That favourable assumption matters.

| Time spacing | Method | All wet cells | Near contacts | Largest vector discrepancy |
|---|---|---:|---:|---:|
| 1 h | Linear velocity | 0.01226 | 0.01425 | 0.099 |
| 1 h | Linear transport | 0.01240 | 0.01448 | 0.103 |
| 1 h | Geometry | 0.01150 | 0.01082 | 0.123 |
| 1 h | Available tide | 0.00447 | 0.01135 | 0.119 |
| 1 h | Available tide and geometry | 0.00194 | 0.00419 | 0.155 |
| 4 h | Linear velocity | 0.15639 | 0.16134 | 1.180 |
| 4 h | Geometry | 0.14983 | 0.13511 | 1.240 |
| 4 h | Available tide and geometry | 0.01894 | 0.03816 | 1.272 |

A lower RMS error comes with worse peaks. The [individual comparisons](withheld.json) give area-weighted and pointwise results, 99th percentiles, direct opening cells and the neighbourhood of the proposed six additions. Earlier known tide and stage information lets us isolate the contribution of the extra correction. It does not establish an operational gain for a forecast without that information.

## The narrow triangles

A continuous field can carry the prescribed extra flow. Give every edge the integrated transport from the geometric graph. Split each triangle into three pieces at its centre. Use a cubic streamfunction on each piece and share the velocity controls along the edges. Five ways to choose those controls all [failed the first numerical test](stream.json). One hourly example with the known tide and area-weighted endpoint values had a flux discrepancy bound of 0.0134 m³/s per edge. The target was 0.000001 m³/s. This is a bound built from unit responses. It need not occur at any particular time.

One triangle, number 38, was more than 34,800 times as long as its minimum altitude. The [coordinate experiment](subframes-conditioning-plan.md) reconstructed the same polynomial on a regular reference triangle, then mapped its transport back. This reduced the bound in the same example to 6.27 × 10⁻¹¹ m³/s. Every shared-edge and budget control passed for all four conductance rules. That fixes a numerical failure.

It also exposed a physical problem. The tide-aware area-weighted correction had a maximum discrepancy of 0.311 m/s, three times the discrepancy of simple hourly interpolation. This occurred at model row 219 in triangle 12737, whose long dimension was only 7.6 times its altitude. In that same method the extra normal transport at the middle of an opening opposed its signed mean 508 times in 15,624 active edge comparisons. The count describes the added transport alone. It cannot tell us which way a meter in the underlying flow would have pointed.

## Does depth tell us which way to route the current?

The [resistance comparison](resistance.json) keeps the initial geometry and compares different weights. The table shows the original grid with the ideal tide, hourly input spacing and the fixed wet support. The last two columns show a continuous cubic with equal weight for every triangle at a shared node.

| Depth dependence | Flat cell RMS, m/s | Flat cell maximum, m/s | Continuous RMS, m/s | Continuous maximum, m/s |
|---|---:|---:|---:|---:|
| Depth | 0.00194 | 0.155 | 0.00252 | 0.274 |
| Depth squared | 0.00198 | 0.101 | 0.00261 | 0.175 |
| Depth to the five-thirds power | 0.00184 | 0.120 | 0.00245 | 0.172 |
| Lower bound on depth | 0.00184 | 0.155 | 0.00242 | 0.225 |

A greater cost in shallow water helps at some peaks. With four-hour spacing the unsmoothed squared and five-thirds depth choices passed all velocity comparisons. Those fields still permit a jump parallel to a shared face, and the hourly peak check failed. None of the 40 combinations of continuous local profiles, depth rules and background inputs passed the combined tests at either spacing. We stopped them before transfer to the larger meshes.

## One minimum-energy current for the whole connected grid

A more radical option allowed all wet triangles to choose a continuous field together. The [global solver](variational.json) had 27,486 shared unknowns. It could change flows across interior edges, with every boundary section held fixed. It minimized the kinetic energy of the extra transport. Two variations gave shallow water greater weight. All three met the numerical requirements.

The kinetic energy version made progress at four-hour spacing with the prescribed tide. The largest discrepancy dropped from 1.180 to 1.074 m/s. RMS dropped from 0.15639 to 0.01907 m/s. It passed every velocity and section threshold in that comparison. Knowing the tide alone gave 0.04210 m/s RMS and a 0.573 m/s maximum. The global method gains average accuracy and restores the section flow, at a cost in peak accuracy against that additional control.

At hourly spacing this same method still put the largest discrepancy at 0.129 m/s against 0.099 m/s for the linear velocity reference. The recorded tide-aware RMS was 0.00203 m/s. Its largest opening-neighbour difference was 0.103 m/s against a 0.093 m/s baseline. Imposing more shallow-water resistance raised the domain peaks to 0.201 and 0.178 m/s. No choice passed both spacings.

## Where the worst discrepancies originate

Both known-tide peaks of the minimum-energy solution were in the same original triangle, 12737, near 38.04388° N, 122.16502° W. We decomposed them using the [native pressure response to each contact](attribution.json). This is a selected worst-point diagnostic. Distances are straight-line distances to mesh edges.

| Input spacing | Time, UTC in December 2026 | Peak discrepancy | Contribution from changing pressure response | Contribution from approximating the missing flow |
|---|---|---:|---:|---:|
| 1 hour | 22 Dec 22:45 | 0.12932 m/s | 0.00050 m/s | 0.12907 m/s |
| 4 hours | 21 Dec 22:15 | 1.07425 m/s | 0.02826 m/s | 1.06569 m/s |

Add the signed vectors before taking a length. The nearest contact, DWR channel 473, was 6.66 km away. The largest contribution came from channel 434, 32.49 km away. Its vector magnitude was 0.0494 m/s in the hourly comparison and 0.499 m/s in the four-hour comparison. Channels 51 and 300 were next in both. This is evidence of a long-range response in the pressure model. It cannot establish that any one of these channels has the wrong measured discharge. The six new openings made much smaller contributions at this particular point.

## Reducing abrupt changes in transport

The [next comparison](viscosity.json) tried a penalty for strong gradients, a projection onto the continuous flow space of the native pressure response in still water, and both together. All three passed the four-hour criteria with the prescribed tide. Combining them gave a four-hour RMS difference of 0.01817 m/s and a maximum of 0.853 m/s.

The highest hourly discrepancy moved. The combined treatment gave 0.00197 m/s RMS and a 0.10586 m/s maximum, now at row 343 in triangle 12294, 32.5 m from opening 27 of channel 464. The threshold for this immediate neighbourhood was 0.09426 m/s. The added flow at the middle of an edge opposed the required mean in 115 of 15,624 active edge comparisons. This was still a failure.

## Keep the flow record and interpolate the pressure instead

Instead of filling in discharge from an hourly record, we used the full original 15-minute channel series. We [interpolated the pressure-driven part of the water transport](pressuretime.json), using the same linear combinations for water crossing each opening. A conservative, continuous correction then supplied the difference at each hidden time. With fixed bank endpoints a natural cubic spline on the retained pressure lowered hourly RMS to 0.00081 m/s. The 0.09726 m/s maximum still broke the 0.09426 m/s rule near the openings. A local cubic gave 0.09731 m/s and the tide fit gave 0.09558 m/s. All three passed the domain peak rule. All three failed the local rule.

A straight bank blocks flow across it. Water can still move along the bank. We therefore released exactly one tangential component at each vertex touching a single land edge, leaving other solid corners fixed. That freed 54 values on the original grid. [Eleven of twelve combinations](slip.json) of spatial and time interpolation passed the velocity and flux checks at both spacings. The exception used a pressure projection alone with linear time interpolation.

We report the combination of a shear penalty, native still-water pressure target and natural cubic time interpolation to show how the same calculation behaved across the grids. The controls use different information. Linear velocity uses the retained snapshots. Pressure alone also knows the exact synthetic tide and pressure forcing. The final estimate additionally retains the section flows at the hidden times. The section count includes all 31 contacts. All velocity values are in m/s.

| Grid and spacing | Linear velocity RMS | Pressure alone RMS | With flow correction RMS | Linear peak | Pressure alone peak | With correction peak | Section misses before → after |
|---|---:|---:|---:|---:|---:|---:|---:|
| Original, 1 h | 0.01226 | 0.00183 | 0.00078 | 0.099 | 0.109 | 0.088 | 11,351 → 0 of 11,532 |
| Original, 4 h | 0.15639 | 0.03082 | 0.01446 | 1.180 | 0.427 | 0.677 | 14,408 → 0 of 14,415 |
| Finer shoreline, 4 h | 0.18272 | 0.04515 | 0.01799 | 1.309 | 0.675 | 1.069 | 2,882 → 0 of 2,883 |

The [finer shoreline transfer](shoretransfer.json) has 93 withheld hourly records, giving 1,475,073 cell-time comparisons. The available archive contains no hidden quarter hours there. All twelve combinations passed the numerical and velocity checks at four-hour spacing. The table reports a benefit in the average difference and compliance with the prescribed boundary flows. Against the pressure-only control, correcting the flow increased both four-hour peaks. A simpler linear pressure blend on the refined grid kept the corrected peak at 0.791 m/s while giving a larger 0.02071 m/s RMS difference.

The price at a single point also matters. At hourly spacing, releasing the tangent raised the count of opposite signs at opening midpoints from 286 to 793 of 15,617 active comparisons for the added transport alone. An integrated edge can be right even when a point disagrees. At four-hour spacing this count was 699 of 19,530 on the original mesh and 140 of 6,324 at the finer shoreline. We have not verified direction of the total current along a launch path with this reconstruction. The extra input history, the known future ends of the intervals and the prescribed atmospheric and tide modes all preclude treating this as a forecast score.

## Can we keep the actual quarter-hour solve?

We also measured the cost of the full pressure correction. In the [first comparison](shoals.json), 163 of 497 frames had less than 0.10 m of water somewhere in the grid. Restricting a precomputed inverse to the remaining wet nodes required a return to direct pressure in 77 of those frames. Two methods that solved a shoreline patch explicitly avoided all 77 returns. The faster patch by median shallow-batch time proved slower on the full mixed run.

| Complete crossing work, same 497 frames | Median of three runs | Largest velocity difference from the stored solution |
|---|---:|---:|
| Direct pressure | 16.83 s | 0 m/s |
| Earlier iteration where fully wet | 12.95 s | 1.49 × 10⁻⁸ m/s |
| Iteration with the additive shore patch | 15.35 s | 2.98 × 10⁻⁸ m/s |

Every method in that mixed run passed all 15,407 release checks. Two strict discrepancies in the native summation appeared identically in all methods. They disappeared when the same velocities were integrated in double precision. We retained the earlier fully wet iteration as the performance comparator.

A [separate ordering test](ordering.json) kept the direct shallow equations and tried three ways to factor their sparse matrices. The smallest factors used 24.77 million stored entries over all 163 steps. The shortest median time among the three new treatments came from a method using 33.66 million entries. On the full mixed trial that selected method took 16.50 seconds at the median versus 15.86 for the repeated earlier wet-only comparator. It lost all three paired comparisons. Direct pressure took 18.48 seconds in this batch. The moving control times illustrate why comparisons across separate batches are unreliable.

Both acceleration trials failed before the expensive mesh transfer. The 497 frames were chosen for comparison of the pressure step only. These times do not include the Delta network, weather, tracking, biology, storage or publication.

## Decision

Keep the full channel clock and the combined free-slip reconstruction for further numerical tests. It needs an independent time window, the full moving trajectory and corrected launch signs at mapped points, a wetting and drying extension beyond the fixed subset, and end-to-end cost measurements. The method has not beaten another forecasting service or been tested against independent field measurements in this study. The new performance variants did not beat the earlier accelerated comparator. No model code or operating data changed.

The [replay guide](reproduce.md) gives the pressure convention, support rules, exact code and registered input identities. [The compact audit](quickcheck.py) checks the public results without requiring the research archives. The [checks](checks.txt) and [input index](sources.json) retain version and provenance information.
