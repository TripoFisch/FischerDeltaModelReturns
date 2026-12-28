# Separate tide shape from the amount of salt entering on floods

[Sturgeon lab notebook](https://tripofisch.com/sturgeon/lab-notebook/martinez-flood-inventory-20261227.html) · Delta salinity · 2026-12-27 · completed

Keeping the imported amount unchanged cut average daily error to 735.2 µS/cm from 747.5. Four of five stations got worse.

## Question

Does a tidal concentration pattern itself cause the inland loss, or does it change how much salt arrives?

## Method

Apply the same four-constituent forecast. In consecutive 24 h 50 min blocks subtract its incoming-volume-weighted mean anomaly from the original forecast, only at records carrying inflow. Use forecast water and boundary only. Keep the terminal partial block separate. Retain the original net incoming conductivity times volume to roundoff in each block. No future observations. Stop on negative concentrations or mismatched charge.

## Measured

Score every control and experimental error in the same lead and station groups. Compare computed incoming load with solver counters and the timing-only impact with the uncontrolled tide. This is a counterfactual diagnostic. A fixed reference inventory is not an observed budget and cannot be made operational from this evidence. Score the same 306 measured coastal hours, and every one of 58 withheld station-days against original, free, initialized, last reading and two-constituent estimates. Report daily MAE, 1–2, 3–5, 6–10, 11–14 and final partial day, individual sites and budgets. Require lower coastal RMSE, lower overall inland MAE and no lead or station MAE loss over five percent for further study as a forecast. Require salt residual below one ppm, unchanged control water and analysis. No matched agency predictions assumed. One sparse event cannot justify operational rollout.

## Results

Keeping the imported amount unchanged cut average daily error to 735.2 µS/cm from 747.5. Four of five stations got worse.

Port Chicago improved from 1,192 to 1,039. Days one and two worsened by 10.3%. Only days six through ten improved as a group.

## Physics

Separating concentration timing and integrated transport reverses much of the error. The original total need not be physically correct.

## Prediction

The apparent gain fails the neighboring-station and early-horizon checks.

## Decision

Use this as a diagnostic only. Do not impose a fixed salt amount.

## Limitations

The imposed load is a counterfactual with no independent observational support. The last block is incomplete.

## Reproduction

Use the attached field report for commands, revision, data requirements and cutoffs. Check the archived summaries offline. Full extraction requires the original files. Use the preserved historical snapshots for exact comparisons.

## Record history

- 2026-12-27 · Registered on December 27 before testing this question.
- 2026-12-27 · Results checked on 27 December UTC. Use this as a diagnostic only. Do not impose a fixed salt amount.

[Evidence and original files](https://tripofisch.com/sturgeon/lab-notebook/martinez-flood-inventory-20261227.html#evidence) · [Record](https://tripofisch.com/sturgeon/lab-notebook/records/martinez-flood-inventory-20261227.json)
