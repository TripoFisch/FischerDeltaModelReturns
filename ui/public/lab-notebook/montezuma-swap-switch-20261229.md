# Does swapping the wider channel also flip a distant pump?

[Sturgeon lab notebook](https://tripofisch.com/sturgeon/lab-notebook/montezuma-swap-switch-20261229.html) · Suisun Marsh · 2026-12-29 · completed

A half-millimetre difference in simulated water level changed a withdrawal decision. About one day later, the two nominally equivalent runs differed at Tom Paine by 951 µS/cm. Replaying the same withdrawals removed 99.92% of that peak difference.

## Question

Can the same four commands explain large Tom Paine salt differences on an independent issue when nominal splitting appears harmless?

## Method

Reverse the previous geometry assignment, intervene on withdrawals one way at a time and compare three equivalent geometries under the one-way pressure law.

## Measured

Actual and effective withdrawals, stage, EC, discharge, conservation and failures.

## Results

On August 19, the prior stage at hour 118 and 35 minutes was 2.19836 ft on the original network and 2.20014 ft after exchanging the branch shares. They straddled the 2.2 ft restart level. Three of the four instantaneous withdrawals diverged five minutes later. There were 480 affected steps. The time-weighted sources already differed at hour 115 and 20 minutes due to solver retries.

Tom Paine conductivity differed by −951.22 µS/cm at hour 141.75. The node contributed −941.64 and the first channel cell −9.58. Imposing the original withdrawal commands on the split left at most 0.738 µS/cm anywhere in the series. Imposing the split commands on the original reproduced −951.24 at the same time. Replacing only the first divergent command still left −951.20.

On November 2 no commands changed. Tom Paine differed by at most 0.0041 µS/cm. With the minimum residual formulation at Discovery Bay, all twelve comparisons across both branch assignments and six issue dates kept the same commands. Network differences stayed below 0.00101 µS/cm, 1.2 × 10⁻¹⁴ ft and 1.35 × 10⁻⁷ in relative flow. None met the separate 0.00001 µS/cm reproducibility test.

## Physics

The pump control amplifies a small numerical difference. Both directions of the intervention identify the withdrawal history as the dominant pathway in August. The early differences in weighted withdrawals and the failed single-command intervention limit attribution to the first switch alone.

## Prediction

These are differences between two calculations with equivalent channel geometry. They do not estimate instrument error or tell us which pumps actually operated.

## Decision

Retain the swapped-width test and the full withdrawal replay as numerical controls. Keep operational settings unchanged.

## Limitations

Command replay is solely for attribution. Simulations cannot establish what pumps actually ran.

## Reproduction

Use tp_swap.py with aug19 and nov02, first xswap then reviewpilot. For August add xfixed, xreverse, xfirst and reviewfull. Follow the node valve study to produce vmin, vmint and vminswap on all six cases. Run node_recheck.py valve.

## Record history

- 2026-12-29 · Registered before inspecting the new numerical results.
- 2026-12-29 · Completed both withdrawal interventions and all twelve inlet-law controls. Retained the stricter failed reproducibility checks.

[Evidence and original files](https://tripofisch.com/sturgeon/lab-notebook/montezuma-swap-switch-20261229.html#evidence) · [Record](https://tripofisch.com/sturgeon/lab-notebook/records/montezuma-swap-switch-20261229.json)
