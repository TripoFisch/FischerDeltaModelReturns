# How well do the low-flow channel and release gates account for total flow?

[Sturgeon lab notebook](https://tripofisch.com/sturgeon/lab-notebook/feather-outlets-split-20261229.html) · Feather River outlet temperatures · 2026-12-29 · completed

The hatchery contribution closes much of the gap. A sizeable 2023 discrepancy remains.

## Question

Is the hatchery already in the fish barrier record, and do the two paths add up to the downstream total?

## Method

Compare Afterbay release alone, plus fixed 600 cubic feet per second, plus fish barrier, plus barrier and hatchery, and the latter at several plausible travel delays. Check hourly and daily closure, storage and direction of errors in 2023, 2024 and a sealed 2026 source transfer. Report what a numerical identity cannot tell us about hydraulic travel.

## Measured

No inference from a residual alone. Require the physical branch ordering from agency documents and consistent measured balance closure in all three seasons. Treat exact reported identities as accounting relationships only.

## Results

Mean absolute hourly disagreement fell from 3.157 to 0.182 m³/s in 2024 and from 3.170 to 0.343 m³/s in 2026 when the hatchery was included.

In 2023 disagreement fell from 10.202 to 7.206 m³/s. Even then the gap exceeded 10% on 181 of 1,897 paired hours. Delaying the low-flow branch by 1, 4 or 8 hours worsened mean agreement in all three summers.

## Physics

DWR documents the hatchery return. The reported total may reflect simultaneous gate settings and still be a poor proxy for downstream arrival.

## Prediction

The observed relationship does not establish how long a change takes to reach each gauge.

## Decision

Keep separate outlets in research. Investigate the 2023 residual before inferring transit or assuming a closed reach.

## Limitations

Historical Feather River investigation. Dates ending June 16–17, 2024 and June 15–17, 2026 were known failures and are explicit diagnostics. The broader 39 starts per year in May, June and July were studied previously. Use no 2025 observations. Only documented station matches and issue-eligible predictors may support forecasts. Measured future inputs diagnose the process only. Temperature screens are water conditions and cannot establish fish exposure or operational cause. No production change.

The later measurements were already known for the downstream stations. The new branch records were locked separately. Reconstructed issue-hour inputs cannot establish original reporting delays.

## Reproduction

Follow the isolated offline replay with matching Feather River archives and run python -B verify_outlets.py all. The public check requires no provider data.

## Record history

- 2026-12-29 · Registered the comparison before evaluation.
- 2026-12-29 · Completed the registered checks and saved the comparisons and research decision. No operational change.

[Evidence and original files](https://tripofisch.com/sturgeon/lab-notebook/feather-outlets-split-20261229.html#evidence) · [Record](https://tripofisch.com/sturgeon/lab-notebook/records/feather-outlets-split-20261229.json)
