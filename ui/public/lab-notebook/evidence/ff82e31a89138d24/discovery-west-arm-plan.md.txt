# Does a separate western response change the apparent need for a valve?

Registered 29 December 2026 UTC using the
[route audit and correction](discovery-route.md) before evaluating
a separate stage model. The 2022 orthophoto,
2024 satellite and July 2025 levee map corroborate the
layout in the [field evidence](discovery-route-plan.md).
Use only the already registered six development issues. Preserve
the [conditional protocols](discovery-lagoon-plan.md) and the
original paired-station support. DBI is measured near the other
mouth. Western stage remains unmeasured. Keep both limitations
explicit through every test.

## Conservation and geometry

Keep the existing stage-area table. Allocate western fraction
a = 0.6639855848106179 from the two principal exterior arms
as the primary case. Repeat at 0.5257381505503367 including
all unresolved display area. Compute each fraction directly
from the [map audit](discovery-lagoon-basins.json). Reserve
the remaining (1 − a) V(z) for water outside the western arm.
Count no cross-levee flow. This is a sealed-side sensitivity
over a single branch. Do not simulate a second response and
claim that the missing pumps are resolved.

At the west mouth retain C = 1125 ft² with the archived both-way
orifice loss. Use the [previous momentum relation](discovery-inertia-plan.md)
in SI units with A = C, 1.5C and 2C for the moving area. Do not
scale C in the exterior loss. Test the following families.

1. Keep both sides on the same pool under the original unilateral
   law, as registered in the lagoon plan. Include the static,
   entrance-only and prior distributed-length variants, the same
   directional-total alternatives and the symmetric control.
   Compare against the earlier static and distributed results on
   identical gradients.
2. For the separate west body reject a direct eastern orifice.
   Test a single west pressure-only opening, the mapped west
   inlet length Lm ≈ 588.47 m and the distributed plug with
   effective length Lm + Lp/3. Here Lp ≈ 3,069.72 m is actual
   [interior center path](discovery-route-map.json), not a
   line through the homes. Check zero net transport over
   the interval against change in stored volume.
3. Couple front and rear bodies. Use two finite-volume storage
   cells, with western area apportioned by the [along-water
   assignment](discovery-route-map.json) up to p = 1/2 of Lp.
   Check p = 1/3 and 2/3. Keep exact row-wise capacity
   a f V(z1) and a (1 − f) V(z2) with f the observed mapped
   area fraction toward the entrance. The exterior accelerating
   length to the first cell center is Lm + p Lp / 2. The internal
   center spacing is Lp/2. The external and internal moving areas
   have the same size in the primary test. At p = 1/2 vary
   the internal area independently to 1.5C and 2C with exterior C.
   Use internal dimensionless local loss 1 as the primary
   alternative and 0 as a passive low-loss control. This spans
   one idealized velocity head and no internal loss. It does not
   estimate resistance of the mapped bends. Use the rear level
   for DBD. Evaluate the front level as a distinct misplacement
   sensitivity, never as a replacement measurement.

At each substep the volume changes are dt (Qwest − Qinner)
and dt Qinner. The rear node has no other throughflow.
Solve both levels implicitly. Test the analytic linear oscillator
limit, still water, sign reversal, energy accounting and a collapse
to one storage using an arbitrarily large interior conductance.
Include the summed closure and each compartment separately.
Use no artificial friction or discharge clipping. Reject water
outside its table, negative volume, positive work from losses,
adverse unilateral drive, a failed root or a mass residual
above one part per million. Require 30 vs 15 s difference below
1 mm RMS. Report any failed numerical precursor before fixing it.

## Evidence and decision

Use matched DBI and DBD observations, the same primary gradient
of 198 minus 197 on the original 300 s hydraulic host and the
[uncertainty checks](discovery-west-plan.md). Compare against the
archived model under the same exterior forcing. Check zero
gradient and the three alternate model gradients and the separate
±5 and ±10 minute western shifts with respect to the eastern
signal. Apply the latter shifts without any added simulated
gradient. Do not retime observations or select a pressure case by
fit. Include ±15 cm pressure datum tests and omit one startup day.
Compare the full post-warmup, +24 to +144 h and week two. Keep
the original +24 to +120 h cutoff explicit. Only the separate
hourly sensitivity may use fewer than 400 observations.
Use the same conditions on RMSE, MAE, majority, single-record
influence, M2 phase and amplitude, and loss threshold as in the
earlier inlet trials. Distinguish changes versus original from
changes versus the isolated west body with static or distributed
momentum. A sign reversal on a credible pressure assumption, area
or storage allocation blocks a portable recommendation.
A gain at DBD does not validate a pump or prove the gradient.
Do not change forecasts or promote a case from this test.
