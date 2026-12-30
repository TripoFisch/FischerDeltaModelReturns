# How much useful lead remains after waiting for another reading?

[Sturgeon lab notebook](https://tripofisch.com/sturgeon/lab-notebook/budget216-latency-20261230.html) · Bay-Delta freshwater budgets · 2026-12-30 · completed

With uniform reporting, a future update reached three quarters of the one-hour targets. The surviving-clock alerts had no usable first-hour update.

## Question

What happens to both forecast error and lead time if an alert is followed by a later revision?

## Method

Use all ordinary relative alerts and independently scheduled tenfold, zero, half and 25%-high trials on the admission panel. Keep unsupported cases and alerts that did not fire.

Compare ignoring the alert, substituting an immediate prior, and responding to the first corroborating arrival up to 15, 30, 60 or 120 minutes later. Keep every target before a revision unchanged.

## Measured

Report absolute and squared error, remaining target coverage, effective lead lost and latency. Preserve all measured targets and raw reference errors.

## Results

A 15-minute wait reached 174 of 232 targets, leaving 30 minutes mean lead on those revised. It helped 43 decisions and hurt ten.

For 54 daily decisions under the uniform scenario, original RMSE was 73.54 m³/s. Later estimates reduced it to 12.20 when evaluated prospectively.

On the surviving clock two daily estimates improved from 8.11 to 5.08 after a mean 69.7-minute wait. Neither could revise even one first-hour target.

## Physics

A new observation has less time left to guide a forecast. Already elapsed targets and all observations remain frozen, including the large Vernalis excursion.

## Prediction

Under uniform 15-minute delay, the one-hour RMSE for 58 alerts fell from 70.79 to 35.69 m³/s when later revisions were allowed. Bypass error rose from 0.70 to 0.77.

## Decision

Keep the original score and distinguish any later revision. Reject automatic alarm-driven refresh across all sites.

## Limitations

A rolling update is a shorter-lead estimate, not a retrospective improvement to the original issue. Artificial perturbations are separate from the ordinary measured record.

A selected set of warning episodes and an overwritten archive clock do not establish the error of a historical issue.

## Reproduction

Follow the offline reproduction guide. Run the synthetic checks, rerun the analysis on the trusted archives and compare the resulting aggregate files exactly.

## Record history

- 2026-12-30 · Registered before evaluation at 18:52 UTC.
- 2026-12-30 · Closed at 18:54 UTC. Keep the original score and distinguish any later revision. Reject automatic alarm-driven refresh across all sites.

[Evidence and original files](https://tripofisch.com/sturgeon/lab-notebook/budget216-latency-20261230.html#evidence) · [Record](https://tripofisch.com/sturgeon/lab-notebook/records/budget216-latency-20261230.json)
