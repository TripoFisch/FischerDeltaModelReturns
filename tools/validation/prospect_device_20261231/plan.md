# Can the crest solve enforce direction and pressure locally when the main river already appears converged?

The rejected Prospect weir trials include small reversed rates near first wetting. The existing device residual is q·|q| minus the signed squared flow law. Its flow slope is twice the largest of |q|, |target| and 0.001 m³/s. The main implicit network accepts a Newton step after checking maximum stage increments and a flow increment scaled by the largest channel discharge. That is a much larger rate than some newly wetted crests carry. A separate local convergence check might retain the same law without forcing small global time steps or changing the whole-network tolerance.

## Isolate the equation

Use only previously archived head pairs from prospect-control-section on the six permitted windows and its 17 complete head histories. Recheck each private file hash and each timestamp. Keep failed and unsupported hydraulic histories labeled, include no station observations or other periods. Never treat any of these trials as a new score or a valid forecast. Preserve the unmodified gate, coefficient, width, datum, crest height and paired levels. First match its direct algebraic flow totals and dry transitions.

Study a *synthetic local compliance test*, not a rerun of the implicit network. On each stored five-minute pair, hold the sampled river level fixed. A positive q points into the northern basin. Take the seed q0 as the ideal rate at the previous sampled pair, or zero on the first step. Use the existing northern tabulated water surface A(z) at the recorded receiving level z. Let the tested level be z + λ(q−q0) with λ equal first to 0 and separately to 0.6 × 300 s / A(z). This represents storage reacting to the flux correction, without rebuilding the rest of the river. A remains frozen for this small correction. Treat each pair independently.

Given adjusted basin level b and river level a, let u and v be their respective positive depths above the crest. Let K be width times coefficient times sqrt(2g). Use the identical rate law M = K max(u,v) sign(u−v) sqrt(|u−v|). Evaluate its piecewise derivative with respect to b when defined. The equation q−M(b(q)) is continuous and increasing. The root lies in the closed interval between 0 and M(b(0)). Use at least 64 bisections as an independent reference, counting floors from floating point at small heads.

## Controls and alternatives

Compare these local iterations, all starting from the predeclared q0 or its bracket projection for the safeguarded alternative. Stop at 40 iterations for each. For the global stopping illustration, require |Δq| below 0.0001 times a hypothetical large channel flow of 1,000 m³/s and separately 10,000 m³/s and |λ Δq| below 0.0001 m. These are stress cases, not a statement of the solver’s actual largest discharge or its step path.

* Reproduce the local squared residual and slope with the existing floor and include the level derivative. Dry devices enforce q=0. Use both illustrative global thresholds. Repeat with a local residual test replacing those thresholds.
* Replace the squared residual by q−M and the slope by 1−λ dM/db. Use both illustrative thresholds and the local residual test. At an exactly equal wet pair use a midpoint fallback. No constant added to the physics.
* Keep the direct derivative but enforce the sign bracket, selecting the midpoint on a nonfinite or outside step. Test acceptance using the local residual and compare with pure bisection at the same 40-step budget. Include a final check after iteration 40.

A local residual pass requires finite rates, no nonzero dry flow above 0.0001 m³/s, no wrong-direction flow above that cutoff, head-equivalent disagreement no larger than 0.0002 m where wet, and direct absolute rate error at most 0.0000001 m³/s. Count the failures of the original head and passivity tests separately from this stricter direct error. Track errors versus bisection, volume-equivalent absolute rate disagreement, active steps, premature stops and iteration counts. Include analytic limiting cases for dry, flow reversal, equality and derivative checks away from nonsmooth boundaries. Use equal mathematical thresholds for every algorithm.

## Decision

A local candidate merits a future separately registered coupled test only if all its supported synthetic rows clear both original and direct checks within 40 iterations and agree with the bisection reference to the same rate tolerance. Prefer fewer total iterations when comparing safe methods, while recognizing unknown coupled cost. Retain adverse results, every rejected host run and sensitivity. Even a uniformly successful local test cannot repair the earlier failed trajectory, prove operating dates or authorize a live change.
