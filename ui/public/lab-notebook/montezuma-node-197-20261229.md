# Why do equivalent channels trip the solver at a different junction?

[Sturgeon lab notebook](https://tripofisch.com/sturgeon/lab-notebook/montezuma-node-197-20261229.html) · Suisun Marsh · 2026-12-29 · completed

A nominally closed entrance at Discovery Bay repeatedly changed mathematical branches during a hydraulic solve. Damping hid most retries but left incorrect accepted flows.

## Question

Does a local nonlinear oscillation at node 197 trigger the remote timing and pumping sensitivity, and can a solver-only correction remove it?

## Method

Identify the exact hydraulic equations and physical features at rejected iterations. Test portable bounded Newton controls on the registered equivalent and unchanged networks.

## Measured

Increment traces, mass and water, acceptance tests, paired hydraulic and EC differences by station and operating date, and computation cost.

## Results

The two rejected steps in the undivided October 3 control both ended at native node 202, source node 197. This is the eastern connection to a modeled storage basin between Indian Slough channels 237 and 238. Aerial and agency evidence is linked with the separate entrance study.

At step 4,423 and iteration 38, the simulated head opposed permitted flow by 7.52 cm. A positive rounding remainder of 9.2 × 10⁻¹⁷ m³/s selected the open branch of the equation. Its next proposed correction was −123.33 m³/s. This large reverse flow was an iteration proposal, never an observed jet.

The original and divided cases had two and three retries respectively, 637 and 655 slow solves, four and five accepted violations of the one-way equation, and 484 changes in the Tom Paine withdrawal commands. Conductivity differed by as much as 318.66 µS/cm. Even the August and November controls had accepted violations, five and two on August 19 and seven and twelve on November 2.

Half corrections, later half corrections and quarter corrections removed October retries. Peak conductivity differences fell below 0.09 µS/cm. Yet the paired cases still had four and six, seven and seven, and seven and two equation violations respectively. Adaptive corrections also left five and six violations and 0.0724% relative Tom Paine flow error, exceeding the 0.01% limit.

## Physics

The direction choice at essentially zero discharge was unstable. A small hydraulic update and a closed water budget can coexist with a failed local inlet equation.

## Prediction

The equally valid geometry check failed for every damping method. No method advanced to a forecast claim.

## Decision

Reject damping as the remedy. Test an equivalent closed and open equation directly, with an independent check of both entrance flows after each solve.

## Limitations

A control pair can diagnose sensitivity but cannot verify the survey or actual gate operation. The previous case motivated this study.

## Reproduction

Build in the isolated offline tree with node197_build.py and its archived patch. Use node197_cases.py with case and arm, nbase then nbaset on August 19, October 3 and November 2. On the other three dates use node197_extra.py for nbase. Each t suffix adds the equivalent divided channel.

Test nhalf, nlate, nquarter and nvector in both layouts for October 3 and run node_recheck.py newton. Inspect the rows for steps 4423 and 4712 and the endpoint residuals in each trace.

## Record history

- 2026-12-29 · Registered before inspecting the new numerical results.
- 2026-12-29 · Rejected the nonlinear damping alternatives despite the lower retry count. Recorded the unstable branch and comparisons against August and November.

[Evidence and original files](https://tripofisch.com/sturgeon/lab-notebook/montezuma-node-197-20261229.html#evidence) · [Record](https://tripofisch.com/sturgeon/lab-notebook/records/montezuma-node-197-20261229.json)
