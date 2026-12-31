# Do Delta branches reverse at different times around junction 121?

[Sturgeon lab notebook](https://tripofisch.com/sturgeon/lab-notebook/junction-exchange-20261231.html) · Forecast scoring · 2026-12-31 · completed

Reversal offsets around junction 121 were short. No routing alternative moved the two-week branch total by one percent in both models.

## Question

Can resolving the direction and timing of water entering a junction change which branch receives the salt pulse?

## Method

We read the two published Delta field sets, used positive flow into each junction and retained the shared 15-minute interval after the actual publication receipt. The two models do not have the same channel count, so we located each branch by ID.

We compared a midpoint mixture with intervals split at reversals, routing according to mapped direction over the first 100 m, and a mixed reservoir. Storage holds the median one-step throughput from the prior 25 hours. We passed the smaller of inflow and outflow and counted any mismatch separately. The Dutch example motivating the test is linked in the plan.

## Measured

Water volume, signed flow and conductivity covariance over full local cycles, direction-change times and conductivity-weighted export per receiving branch. Times are UTC and flow is in m³/s.

## Results

Channel 258 connects junction 121 to 213. Channel 259 then connects 213 to 86. At 213 the median modeled reversal offset between 258 and 259 is about one tenth of a minute in both solutions. At 121 the median absolute offsets of 258 to its three neighbours span roughly six to nine minutes. Every branch reversed 55 times.

At junction 121, the three Sturgeon alternatives changed the integrated conductivity-weighted export into 258 by +0.113%, +0.094% and +0.123%. Reference differences were +0.111%, +0.115% and +0.129%. The largest second-week shift across all three junctions and both models was below 0.76%.

The largest unmatched share of water was about 0.21% of all incident volume. Relative tracer closure error stayed below one part in ten trillion for every test on the matched fraction.

## Physics

At 121, both inflows and outflows split across multiple branches for about 327 hours. Resolving these paths changed the time distribution of transport but not the integrated total enough to trigger a larger trial.

## Prediction

No gauge prediction was made. This comparison concerns model structure only.

## Decision

Do not change the junction routing from this check. Investigate salt contrast along the connected channels and the upstream boundary first.

## Limitations

These are two model solutions for one issue, not independent field observations. The source signal is channel mean conductivity, not salt mass or junction-face concentration. Interpolation does not provide sub-minute measurement precision.

The common interval began at the first stored time after issue and covered 335.75 hours. Exchange is diagnostic and does not feed candidate concentrations back to the network. Local mismatch could include unrepresented lateral fluxes.

## Reproduction

With the pinned repository Python package and compiled field reader, run exchange.py with the immutable cycle 20261231T0115Z and a destination JSON path. Both publication receipts were at Unix second 1798683881. Check input digests against flux.json.

## Record history

- 2026-12-31 · Registered the protocol before opening new results.
- 2026-12-31 · Do not change the junction routing from this check. Investigate salt contrast along the connected channels and the upstream boundary first.

[Evidence and original files](https://tripofisch.com/sturgeon/lab-notebook/junction-exchange-20261231.html#evidence) · [Record](https://tripofisch.com/sturgeon/lab-notebook/records/junction-exchange-20261231.json)
