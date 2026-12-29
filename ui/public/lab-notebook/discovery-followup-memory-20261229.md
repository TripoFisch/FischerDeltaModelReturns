# Does a salt discrepancy shared by two earlier periods transfer to unseen gauges?

[Sturgeon lab notebook](https://tripofisch.com/sturgeon/lab-notebook/discovery-followup-memory-20261229.html) · Discovery Bay · 2026-12-29 · completed

Taking only the salt discrepancy shared by two earlier windows improved all 12 affected station periods, including six at withheld sites. The calculation is a diagnostic of missing salt supply, not a change in the physical forecast.

## Question

Can stricter agreement between earlier supplies avoid the reversal that defeated the one-window estimate?

## Method

Use only unwithheld local donors and the two immediately preceding periods. Compare three levels of required agreement against the unchanged output for the same dates.

## Measured

Previous supply consistency, adjusted and untouched cases, held sites, paired errors against recorded and held values, and aligned QUAL results.

## Results

The agreement rule kept all reports unchanged through October 3. On the three later starts the common signal from Victoria Island and West Canal was 11.86, 69.11 and 74.31 µS/cm. No withheld station supplied an estimate. The common component is the smallest signed magnitude among four earlier means with consistent sign.

Across all 26 local station periods, modeled error after that subtraction averaged 54.56 versus 75.77 µS/cm. The two withheld local stations moved from 73.75 to 50.63 across 12 periods. All six altered withheld periods improved. The other 221 of 233 regional assessments had no adjustment.

For the original hydraulic model mean regional error fell from 433.93 to 431.56 µS/cm. Wins over the last reading rose from 96 to 101 of 231. There were no new losses over 5% in any supported lead. On 21 aligned QUAL comparisons the mean moved from 853.08 to 846.80 against 859.41. The win count stayed at 14.

Requiring every earlier subperiod to remain beyond a centered fluctuation improved eight of eight changed periods. The nearby average was 66.23. The earlier median after sign confirmation looked better at 48.01 but lost four lead checks and one QUAL comparison.

The common-minimum and fluctuation rules passed their own within-arm tests across all four hydraulic archives. The split-basin arms still had one lead failure versus the unchanged model. These comparisons cannot justify the basin replacement.

## Physics

The consistent direction at gauges outside the donor set warrants tracing salt origin and circulation. The offset removes a report discrepancy without moving an equivalent quantity of salt in the model.

## Prediction

This is a conditional replay signal selected after examining earlier development failures. Data publication and field reliability remain unverified. No operational forecast or independent future score is claimed.

## Decision

Retain the minimum common signal as a research diagnostic. Challenge its timing, observation uncertainty and range immediately. Keep the solver and reported forecasts unchanged.

## Limitations

These are conditional sensitivity calculations with known historical outcomes. A constant concentration offset does not transport or conserve waterborne salt.

## Reproduction

Run python inlet_memory.py using the same summaries as inlet_salt.py. memory-starts lists every donor, applied interval and unavailable start. In memory-decision, pass_all compares each adjustment only to its own original hydraulic arm. The separate vs_archived_failures count compares to the original model.

## Record history

- 2026-12-29 · Registered before inspecting the new numerical results.
- 2026-12-29 · Completed the two earlier-window comparisons against real, held and matched site periods and retained unchanged cases.

[Evidence and original files](https://tripofisch.com/sturgeon/lab-notebook/discovery-followup-memory-20261229.html#evidence) · [Record](https://tripofisch.com/sturgeon/lab-notebook/records/discovery-followup-memory-20261229.json)
