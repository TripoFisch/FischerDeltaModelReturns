# From a change in weather to a change in river temperature

## Primary comparison

The [earlier 39-start summer calculation](../bay_afterbay_heat_20261229/methods.md) used a branch and weather model, with the 14-day comparison over nine stations. The [later 111-start calculation](../bay_afterbay_fall_20261229/methods.md) used a seasonal pulse and eight stations. We preserve both. These periods do not overlap each other. Within each period, starts share targets. The common public evidence covers the outlet-side station FTA and FOW and Gridley downstream.

Keep the starting release sum constant and use the atmospheric response at the measured volume and temperature. Subtract the forecast of a single mixed pool from that of northern and southern pools in series. Add the difference at FTA and half the difference at each downstream station, if the issued final week of air forecasts averages below the issue day's air forecast. Otherwise the primary estimate retains its earlier value. Only the physical correction uses fixed flow. All other parts of the forecast retain their original inputs.

Alternative corrections use the warming launches alone, ramp the change from zero to full strength over a 3°C projected decline, or compare a trailing three-day forecast with the issue day. The rolling signal repeats initial air once at the start. Another trial ignores positive air departures during the reservoir calculation. The trial named recovery keeps each new minimum in the projected air departure through the rest of the days. This extreme limits modeled reheating. It cannot establish that warming truly stops.

## Surface and throughflow

The [conserved heat calculation](../bay_afterbay_heat_20261229/hz_budget.py) supplies an initial balance for two pools, each split into an upper quarter and a lower moving volume. A passive comparison keeps fixed vertical exchange. In the mixing experiment, if both modeled temperatures are above 4°C and the upper layer is colder, reduce the difference by half or remove it completely. Heat removed from the deeper layer enters the surface in proportion to layer volumes. The computation acts on remaining storage after export. A separate calculation raises exchange throughout both pools when imposed atmospheric equilibrium is cooler than at least one surface.

The three earlier GEFS samples per day define three equal intervals. These intervals omit some of the daily cycle and cannot reconstruct actual solar radiation or nighttime heat flux. A comparison uses their mean and another reverses their order. All preserve the same daily mean. Run at 12 steps per day and check the main layered comparisons at 24. The primary unlayered temperature correction retains the original eight steps, with a refined version using 12.

[The synthetic checks](synthetic.json) cover no change, no support, conservation and density ordering. The new calculation also reproduces the previous equations at the same timestep. In the initial pass, the first later-season run stopped at the previous array layout assertion. [The driver](bl_layout.py) restored the earlier input copy order with the same assertions. It reproduced the complete earlier summer results before completing all three autumn comparisons.

## Verification

Weighted daily results average the mean squared errors of the participating stations, then take the square root. Each target is also counted with equal weight within its gauge in the stress tests. Whole blocks of seven spring or fourteen autumn starts are removed separately. Preserve the alternate clock across the autumn changeover, the one-hour delay and the stricter starting share and closure checks.

Keep the [warm-week limits](../bay_bounded_heat_20261229/methods.md) for the first 22 spring starts. The later thermal screens count daily mean temperatures outside the two existing windows, then days outside each week. A missed weekly first event uses day eight. The formal thermal gate checks the two types of daily calls in each window and every temperature perturbation for the later period. In spring it checks both errors for any consistent assignment of the unresolved observed weeks. Nothing in this experiment measures a fish response.
