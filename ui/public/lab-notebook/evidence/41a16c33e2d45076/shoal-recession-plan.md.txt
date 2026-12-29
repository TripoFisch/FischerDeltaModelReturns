# Can flow history describe the next two weeks of freshwater supply?

If an operator had a timely equivalent of the full water balance, could rising and falling river contributions forecast the outflow index better than holding the latest value?

## Design

Use historical DWR Dayflow in the pre-authorized years only. Never join calendar gaps. A historical issue is at the ending midnight of a fixed Pacific standard day, after its complete account. This is hypothetical timing. Repeat with the latest complete account delayed by two and seven days. For each common issue require 28 preceding daily accounts and a complete following fourteen. Score all daily starts separately for 2021, 2023 and 2024. Repeat with nonoverlapping starts from each first issue, every fourteen days. Preserve the same starts across all latency conditions.

The baseline holds the last allowed OUT. For a simple flow response use the change in OUT over the last three days divided by three. Extend the slope with geometric damping, adding exp(−k/3) of it on the kth day, k starting at one. For a second method sum separate changes of SAC, SJR, YOLO, residual inflow, exports and CD with e-folding times of 5, 5, 2, 2, 1 and 1 days. These are fixed test scales for larger, smaller and managed terms respectively. Preserve signs on residual and depletion, prevent the named river and export terms falling below zero only in the changed estimate, then add their signed changes to prior OUT. Also try the conservative treatment holding rain- and management-sensitive exports and CD unchanged. Never truncate net OUT.

Test a high-risk alternative based on earlier water budgets, with no use of later analogues. Use every eligible earlier seven-day trajectory of all six signed terms, each scaled by the larger of 10 m³/s and that term’s absolute current seven-day mean, and calculate ordinary Euclidean distance from the present seven-day state. Require earlier analogues to finish their whole fourteen-day path plus the latency before the first day of that state. Average the five nearest earlier changes in OUT with equal weights. Use persistence when fewer than five such paths exist and label these cases. Do not select a model on 2021. Exclude all data outside calendar 2021, 2023 and 1 January–30 September 2024.

## Evidence and decision

Keep daily and cumulative signed, absolute and squared errors. Report flow direction failures and individual issue counts. Compare by year, age, horizons 1, 3, 7 and 14 days, week two, all fourteen days, and the every-fourteenth-day subset. Report the fractions of issues improved over the delayed persistence benchmark.

Require no unsupported daily account, at least one percent lower daily-pooled RMSE and lower mean absolute error over fourteen days in all three calendars, no deterioration over five percent in days 1–3 or week two, and no new flow sign failures. Require the same direction on the nonoverlap check and no reversal on inputs delayed by two days. Require the seven-day delay as a sensitivity only. Hold any result affected by chronological leakage. Do not translate an accounting comparison into a claim of issuing actual forecasts.

## Calendar and protection

Offline research alongside Sturgeon 2.1.3. Reuse the publicly identified terrain and the NOAA CO-OPS records from the earlier Bay strait and coastal shelf experiments. For river diagnostics only, allow California DWR Dayflow water-year files 2021 through 2024 filtered to calendar dates in 2021, 2023 and 2024. Exclude any water-year 2025 file, even when the UTC forecast starts in 2024. The already staged 2024 Freeport USGS discharge from 1 January through 16 September is a separate diagnostic. Do not request other measurements. Use the original annual windows and eligibility rules. The 2022 fit through December 28 drives the 2023 development and 2024 transfer replays. A separate 2020 fit through December 27 drives the earlier 2021 check. The clock cutoffs and region exclusions of those studies still apply. Do not use 2025 or protected C97, Delta or other holdout data. No deployment.

The timestamps constrain access in each reconstruction. Historical data may include corrections and do not establish actual first receipt. This is a new method on previously examined years. Those years are not new blind observations. Report every eligible gauge, current meter and failure. Distinguish depth-integrated flux from point readings and numerical conservation from agreement with the world. Do not calibrate against any evaluation window.

## Limits

No annual Dayflow record is assumed to have existed as a live daily feed. Calendar 2021 is a short and relatively low-flow analogue library. Nested test windows and annual revisions limit precision. Forecasting a computed balance is distinct from improving the actual movement of seawater.
