# Enforce local geometry while solving for the water

In both issues the offset trial passed the linear water solve but exceeded the coastal gradient or jump screens. The strongest isolated slope violations were on triangles touching the shared boundary. A fixed global weighting also failed. Do not tune a weight against the two issues.

## Hypothesis

Use the constrained turn trial's pressure solution with the offset trace construction. A spatially constant normal transport offset on the shelf preserves its original nonconstant profile on each edge. The entire added depth transport in each shelf triangle can therefore be one constant two-component vector. The velocity response divides this vector by local water depth. A steeply sloping bed can generate excessive shear even with an innocuous integrated normal speed.

Before committing the result, express each displacement vector as a linear function of the triangle's three outgoing flux changes. Enforce the original gradient, speed and tangent jump limits with convex inequalities in the same wet-cell solve. Use the original lower-gradient carrier as the shape anchor by physical role, checking the issue actually supplies the lower baseline gradient there. The other mesh receives the compensating polynomial lift. The method is unavailable if the assumed ordering reverses. Unchanged objective, active-direction and protected masks. No new observational information.

Bound the gradient at the minimum wet depth of each triangle. The norm is convex in inverse depth squared, and the other endpoint at zero is the unchanged original velocity gradient. For speed use the sufficient condition that the perturbation alone is no more than the prior mesh maximum speed, at the minimum depth. Bound adjacent jump by that maximum at the minimum shared depth. Add violated cones to a sparse solve, check the entire reconstructed field after solving and retain every failure. Permit up to 24 constraint passes. Use a small numerical interior margin of 1e-6 of each cone radius. Fail closed on any unverified solution. Compare the previous offset and the new pressure response on all hours of both issues, including the original nominal-source split.

A pass requires the original water, speed, divergence, jump and gradient screens at every tested time and zero changed velocity inside the Golden Gate. Report every active reversal at opposed artificial contacts, edits near protected cells and remaining jumps. A pass remains a spatial result. The no-turn and whole-cell-lock failures are separate and cannot be removed by this addition.
