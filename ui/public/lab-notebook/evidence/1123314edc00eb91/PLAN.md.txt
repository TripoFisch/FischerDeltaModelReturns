# Water flux with varying depth and velocity

## Question

The paired Delta correction already passed the operational midpoint checks. For two linear fields along a face, the exact integral of their product also contains a term proportional to the product of their end-to-end changes. The first replay found 0.050 m³/s RMS mismatch per mouth in the added flow using this rule. The unaltered reference has a much larger residual. Can the two conventions be made compatible without sacrificing shoreline closure or inducing large local velocities?

## Frozen support

Use only the 31 December 2026 01:15 UTC issue and its immutable paired forecast. Adopt the preceding registration's first and last active hourly clocks, proposed channel changes and all 25 crossing identities. Use the real 36 inlet edges, 66 paired edges and open boundary. Keep the same wet pressure response in the interior and same incoming physical divergence. Compare the original unrounded perturbation and the accepted decoded conditional replay to the alternatives. Do not alter pressure history, the zero-forcing control, reference edition, release archive or scoring rules. No observations, later forecasts or forecast skill claims.

## Trials before checking answers

1. Recover the boundary perturbation by minimum squared velocity adjustment with the exact integrated product on each wet face. Preserve shoreline zero-normal transport under that rule. For a partially wet segment integrate the linearly tapered wet portion only and do not move dry nodes. This may fail the published midpoint rule.
2. Require both rules on sloping faces by assigning the same required normal component at each end. At each boundary node solve the incident equations only, checking rank, compatibility and the amplification at near-parallel faces. Use the stronger equal-end condition on flat faces as a stress test only.
3. Preserve each operational face by projecting additional integrated-discharge constraints into the space of all velocities that leave the original normal means unchanged. Require the new inlet constraints per channel, the new seam constraints per paired edge and the open ocean in aggregate. Preserve all shoreline midpoint constraints and explicitly measure integrated shoreline leakage.
4. If exact pointwise constraints amplify local speeds, test a bounded least-squares response with one natural unit of velocity change penalized against one unit of endpoint-normal mismatch on supported slopes. Keep the pressure and the operational midpoint convention intact. Do not choose weights by score.

## Gates

Evaluate projection, float32 addition to the original currents and decoded budgets separately. At each experiment report the new contribution against the same target and the absolute transport discrepancy. Require both midpoint and linear-depth increment closure within 0.01 m³/s plus two parts per million per mouth, shared edge and ocean total. Require both conventions to stay within 0.01 m³/s per wet land face, no adverse dry correction or newly critical speed and no material extra disturbance. Reject a correction with larger maximum velocity change than the original by more than one percent, or more than one percent extra integrated perturbation energy. Count any failed time explicitly. Use independent bracketing checks for the final float32 roundoff. Report physical budget changes independently of real-world forecast accuracy. This is a separate research check and cannot change the delivered implementation.
