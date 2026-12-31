# Can a newly wet overflow enforce its own flow direction?

[Sturgeon lab notebook](https://tripofisch.com/sturgeon/lab-notebook/prospect-device-20261231.html) · Forecast scoring · 2026-12-31 · completed

A bounded correction for the local overflow rate converged on every saved head pair. A stopping rule scaled to the whole river could stop while the small device still had the wrong pressure or sign.

## Question

Would a local rate check avoid premature convergence of a small overflow inside a much larger river solve?

## Method

Reproduce 17 saved head trajectories and both directions of the original algebraic law. Preserve every flag from the earlier hydraulic rejection. Compare fixed water levels with a small synthetic response of the northern basin to a corrected flow.

Try the squared equation, the signed discharge with its analytical derivative, a bracketed version and pure bisection. Compare two illustrative global stopping scales and local convergence. Check dry, free, reverse and drowned states independently against a 72-step bisection.

## Measured

Convergence and update counts, sign, implied pressure head, direct rate errors, disagreement with a bisection reference and equivalent error volume.

## Results

There were 68,400 five-minute pairs per test, 2,971 wet under the stored levels. These include repeated physical periods at different solver precisions.

With storage responding and the illustrative 1,000 m³/s scale, the squared update failed 110 pressure or direction checks. A local stopping check on the squared equation resolved those, but one pair still exceeded the stricter direct rate tolerance at 40 steps.

With local stopping, both direct-rate updates and bisection cleared every case. The bracketed update took at most three corrections per pair with storage responding, compared with four for the direct unbounded step and 29 for bisection. The bracketed method had the smallest total update count.

## Physics

The pressure law is unchanged. Bracketing limits an opening to the rate and direction allowed by a monotone local water balance. Exact equality is a special case for the derivative.

## Prediction

No forecast was scored. This uses frozen simulated heads and a separate scalar response. It is not a reproduction of the full Newton trajectory, a speedup measurement or an acceptance of the existing coupled runs.

## Decision

Advance the bracketed local update to an isolated coupled test with unchanged tolerances and no-crest controls. Preserve the previous rejection and keep the production solver unchanged.

## Limitations

One of 18 input trajectories never converged. Other source trajectories failed hydraulic tests. They provide algebra stress cases only. The global scales are synthetic, water-area response is linearized and the river side is fixed.

## Reproduction

With the earlier control and overflow modules on the study path, run test_device.py and device_local.py PRECISION NEW_OUTPUT against the private prospect-control-section histories.

Recompute the summary from rates.csv with verify_device.py. Native references are Device::law and Structure::device_equations in gate.rs and the global flow and stage tests in saint_venant/mod.rs.

## Record history

- 2026-12-31 · Registered the protocol before opening new results.
- 2026-12-31 · Advance the bracketed local update to an isolated coupled test with unchanged tolerances and no-crest controls. Preserve the previous rejection and keep the production solver unchanged.

[Evidence and original files](https://tripofisch.com/sturgeon/lab-notebook/prospect-device-20261231.html#evidence) · [Record](https://tripofisch.com/sturgeon/lab-notebook/records/prospect-device-20261231.json)
