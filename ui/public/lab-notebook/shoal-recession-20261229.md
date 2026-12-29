# Can flow history describe the next two weeks of freshwater supply?

[Sturgeon lab notebook](https://tripofisch.com/sturgeon/lab-notebook/shoal-recession-20261229.html) · Bay and coastal interfaces · 2026-12-29 · completed

Prior hydrographs helped in 2023 but regressed sharply in 2024. No extrapolation beat the simple hold across the required tests.

## Question

If an operator had a timely equivalent of the full water balance, could rising and falling river contributions forecast the outflow index better than holding the latest value?

## Method

Use historical DWR Dayflow in the pre-authorized years only. Never join calendar gaps. A historical issue is at the ending midnight of a fixed Pacific standard day, after its complete account. This is hypothetical timing. Repeat with the latest complete account delayed by two and seven days. For each common issue require 28 preceding daily accounts and a complete following fourteen. Score all daily starts separately for 2021, 2023 and 2024. Repeat with nonoverlapping starts from each first issue, every fourteen days. Preserve the same starts across all latency conditions.

The baseline holds the last allowed OUT. For a simple flow response use the change in OUT over the last three days divided by three. Extend the slope with geometric damping, adding exp(−k/3) of it on the kth day, k starting at one. For a second method sum separate changes of SAC, SJR, YOLO, residual inflow, exports and CD with e-folding times of 5, 5, 2, 2, 1 and 1 days. These are fixed test scales for larger, smaller and managed terms respectively. Preserve signs on residual and depletion, prevent the named river and export terms falling below zero only in the changed estimate, then add their signed changes to prior OUT. Also try the conservative treatment holding rain- and management-sensitive exports and CD unchanged. Never truncate net OUT.

Test a high-risk alternative based on earlier water budgets, with no use of later analogues. Use every eligible earlier seven-day trajectory of all six signed terms, each scaled by the larger of 10 m³/s and that term’s absolute current seven-day mean, and calculate ordinary Euclidean distance from the present seven-day state. Require earlier analogues to finish their whole fourteen-day path plus the latency before the first day of that state. Average the five nearest earlier changes in OUT with equal weights. Use persistence when fewer than five such paths exist and label these cases. Do not select a model on 2021. Exclude all data outside calendar 2021, 2023 and 1 January–30 September 2024.

## Measured

Keep daily and cumulative signed, absolute and squared errors. Report flow direction failures and individual issue counts. Compare by year, age, horizons 1, 3, 7 and 14 days, week two, all fourteen days, and the every-fourteenth-day subset. Report the fractions of issues improved over the delayed persistence benchmark.

Require no unsupported daily account, at least one percent lower daily-pooled RMSE and lower mean absolute error over fourteen days in all three calendars, no deterioration over five percent in days 1–3 or week two, and no new flow sign failures. Require the same direction on the nonoverlap check and no reversal on inputs delayed by two days. Require the seven-day delay as a sensitivity only. Hold any result affected by chronological leakage. Do not translate an accounting comparison into a claim of issuing actual forecasts.

## Results

Across 922 starts, holding outflow steady gave 14-day RMS of 261.3, 490.9 and 349.7 m³/s in the three calendars. Five earlier paths gave 278.1, 466.9 and 657.9 m³/s.

The earlier-path method produced eight sign errors in 2023. It improved only 57 of 260 starts in 2024. Net trends, separated component trends and holding managed terms failed the transfer rules as well.

## Physics

An earlier hydrograph cannot tell us when new rain, reservoir decisions or pumping will change the balance. The comparator is the revised DWR account.

## Prediction

The forecast clock was hypothetical. No gain survived the earlier paths, calendar transfer and latency controls.

## Decision

Reject all four replacements for the hold benchmark. Do not use retrospective Dayflow as an issued input.

## Limitations

No annual Dayflow record is assumed to have existed as a live daily feed. Calendar 2021 is a short and relatively low-flow analogue library. Nested test windows and annual revisions limit precision. Forecasting a computed balance is distinct from improving the actual movement of seawater.

A physical model test cannot authorize an operational change. No deployment.

## Reproduction

Run quickcheck.py for the compact numerical audit, then use the linked replay guide for the complete computation. The input index distinguishes historical publications, station files and code identities.

## Record history

- 2026-12-29 · Registered hypotheses, calendar and acceptance rules before the calculation.
- 2026-12-29 · Reject all four replacements for the hold benchmark. Do not use retrospective Dayflow as an issued input.

[Evidence and original files](https://tripofisch.com/sturgeon/lab-notebook/shoal-recession-20261229.html#evidence) · [Record](https://tripofisch.com/sturgeon/lab-notebook/records/shoal-recession-20261229.json)
