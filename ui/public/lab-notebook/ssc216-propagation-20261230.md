# Does a better incoming estimate help inland gauges?

[Sturgeon lab notebook](https://tripofisch.com/sturgeon/lab-notebook/ssc216-propagation-20261230.html) · Bay-Delta water pathways · 2026-12-30 · completed

More accurate incoming sensor estimates made Mallard Island worse. Most of the change came from the supplied amount.

## Question

Does predicting the incoming tide at Benicia improve inland forecasts through its timing, total sediment supply or both?

## Method

Change only the post-issue ocean boundary. Apply the wake, preserve original incoming mass over modeled tidal blocks, or retain new mass at a constant concentration per block.

## Measured

Check initial mass, source accounting and inland verification at the same matching quarters, including both weeks and the paired last-reading benchmark.

## Results

The first block check caught rounding of a single-precision sum of flows. Repeating the sum in double precision preserved the stored water and passed the same mass tolerance. Each transport budget also closed.

The average increase in modeled concentration at Mallard was 1.62, 0.92 and 0.51 mg/L by start. October and November 2 errors increased. November 19 improved from 4.916 to 4.729 mg/L. The change in Rio Vista root mean square error was about 0.001 mg/L and the three remaining stations changed less.

On the paired inland set the new result was 5.687 mg/L against 5.609 for the original simulation and 4.799 for the most recent measurement. Neither alternative passed the checks.

## Physics

All runs kept the same starting water and sediment. Preserving the prior incoming mass within 25-hour blocks did less harm than preserving the new mass at a constant concentration.

## Prediction

The wake raised Mallard Island root mean square error from 4.752 to 5.140 mg/L. The timing-only trial gave 4.816 and the amount-only trial gave 5.094.

## Decision

Keep the current boundary. Investigate the fraction of the lower sensor signal actually transported into the Delta.

## Limitations

Archived boundary and flow records can include later revisions. Optical estimates are indirect. Three reused development windows do not establish live forecast accuracy.

The positive flow used to split timing from amount is a modeled boundary quantity. Its block sum does not replace the solver's transport balance or measure actual cross-section load.

## Reproduction

Follow the offline reproduction guide. Run the synthetic checks, then replay and score the trusted archived inputs. The driver checks the numerical evidence against its recorded digest.

## Record history

- 2026-12-30 · Registered before evaluation at 15:28 UTC.
- 2026-12-30 · Closed at 15:36 UTC. Keep the current boundary. Investigate the fraction of the lower sensor signal actually transported into the Delta.

[Evidence and original files](https://tripofisch.com/sturgeon/lab-notebook/ssc216-propagation-20261230.html#evidence) · [Record](https://tripofisch.com/sturgeon/lab-notebook/records/ssc216-propagation-20261230.json)
