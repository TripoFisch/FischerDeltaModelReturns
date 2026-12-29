# Can a tide correction improve the timing of an independent hydraulic calculation while retaining its slow transport?

Registered December 29, 2026 UTC before evaluation.

Errors in fast phase and in total river volume have different causes. A fast correction alone cannot stand in for missing discharge.

At the four paired 2026 solver locations use the same historical hydraulic time series as meter_tides.py and no observed future values. Use a centered 25-hour rolling filter with shortened end windows on prediction only. Test the raw water, raw plus the oscillating part of the quarter nonlinear increment, replacement of 25% or all of the fast signal with the predicted tide and the reversed increment. Subtract the exact time average of each change before addition. Verify net volume is unchanged in the whole trace. Compare fast and slow RMS errors on common centered support, both weeks and sign changes. Do not insert pointwise flows in any hydraulic cell.

Require at least 90% prior support on 21 days and 90 of the last 100, no gaps beyond 12 hours. At least 80% whole and within each scored window. Report equally weighted errors, gains, misses, sign and day 14. Require mean and median improvement, no >5% weekly or entire deterioration and check both delays, ±15 minutes and ±3% and unqualified readings. Keep event and net volume checks separate. Report harms. No promotion from repeated dates, isolated site outputs or historical forcing.

Replayed USGS continuous discharge 00060. Later revisions and delivery times unknown. No 2025 access. Prior predictions are sealed before scores. The 2022–24 and 2026 dates were used in earlier studies. June and December of 2016 and 2020 are separate tests of this rule. No common issued external reference identified. Peak times and sign are diagnostics, not ecological thresholds.
