# Was the Tom Paine pocket just smoothing pump switches?

[Sturgeon lab notebook](https://tripofisch.com/sturgeon/lab-notebook/montezuma-terminal-step-20261229.html) · Suisun Marsh · 2026-12-29 · completed

Using each water step exposed a problem the quarter-hour shortcut missed. The head often reversed twice between readings, and every physical pocket worsened September’s final day.

## Question

Does terminal exchange still improve the local comparison when all three water steps per reading are retained?

## Method

Repeat the original transport exactly. Compare five-minute turnover, direction, storage change, freezing and simple temporal averages on identical readings.

## Measured

Paired station error, lead vetoes, holds, independent numerical identity and mass accounting across the terminal exchange.

## Results

All six controls reproduced the previous station traces, including western comparisons. In the August forecast the modeled flow changed direction 2,192 times. Both directions occurred within 1,301 of 1,344 quarter hours. In the September forecast that happened in 1,005 intervals. These are modeled reversals, not observed pump cycles.

At the original location, using the final sample of each quarter hour as the inflow reproduced 437.98 µS/cm. The five-minute terminal calculation based on integrated node concentration gave 363.02, versus 472.18 without a pocket. Taking a three-sample average gave 443.95 and a causal 15-minute exponential average 441.62.

The integrated pocket reduced error on all five original fully supported dates. Gains of 424.44 and 114.18 µS/cm on August 19 and September 3 account for most of the difference. Whole-hour scoring and a paired single-reading deletion retained gains of 111.38 and 108.79 on average. The supplemental November 19 score worsened by 4.07.

On September's final day the integrated pocket worsened error 7.59% at the current point and 9.58% at the surveyed platform. The timing shortcut showed less than 1% harm at the current point. All three reservoir lengths and six water treatments missed the 5% test when sampled at the actual water cadence.

Allowing storage to expand and drain changed the full-window mean to 362.60 µS/cm under integrated inflow. Its September final-day error still increased by 7.66%. The simple averaging controls avoided these large losses, but we lack evidence that the gauge reports either average.

## Physics

Sign and volume changes within the reporting interval matter. The physical calculation did more than a generic smoother, yet the simulated volume reversals came from modeled water and switch rules. The exchange balance was local and the river itself was unmodified.

## Prediction

The large gains did not survive all horizon and supplemental checks. The coarser apparent success cannot justify changing the station operator.

## Decision

Reject the physical sampling change and retain the earlier nominal scores only as diagnostic evidence. Investigate assignment of the two incoming drain loads independently.

## Limitations

These diagnostic concentrations do not feed water or salt back to the simulated network. The November 19 station was available only in retrospective verification.

## Reproduction

Run tp_terminal_step.py oct03 aug19 sep03 nov02 oct18 nov19 report after the original resolution and terminal studies. Each transport repeat must reproduce the prior arrays. Use tp_terminal_step.py score report to regenerate the analysis from verified private histories.

## Record history

- 2026-12-29 · Registered before inspecting the new numerical results.
- 2026-12-29 · Exposed the real five-minute controller timing and completed every pocket and timing control on all six starts.

[Evidence and original files](https://tripofisch.com/sturgeon/lab-notebook/montezuma-terminal-step-20261229.html#evidence) · [Record](https://tripofisch.com/sturgeon/lab-notebook/records/montezuma-terminal-step-20261229.json)
