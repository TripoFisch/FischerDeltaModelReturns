# Locked transfer design

The previous Feather ledger showed that splitting the low-flow arrival changed the first six hours of a discharge forecast. Short-term gains were largest in one summer with a disputed Thermalito release. This trial freezes all code, inputs and criteria before opening the new CDEC station histories.

## Timing and source selection

Use three unfamiliar winters and one previously used summer for a separate overlap check. Each supply window starts January 4 at 08 UTC, or May 12 for summer. Three consecutive 21-day queries overlap at their endpoints. The first week initializes the local gauge and supply histories. At a given launch use at most the sample one hour earlier. Repeat with two hours withheld. Winter stays before daylight time. For the summer stress subtract one hour from JSON timestamps. No later observation may influence the earlier state. Group TFB 20, TAB 272 and THA 85 at hourly frequency and GRL 1 and 20 plus ORF 20 at event frequency. Keep only actual hour endpoints. Flagged but numerical readings remain. Do not use a backfilled value as truth.

The 2018–20 summers have no TFB 20 or TAB 272 support in the original station catalogue. Neither a reconstructed flow nor a substitute gauge belongs in the exact low-flow transfer. No new request targets those unsupported dates. The first three winters present an independent timing challenge for this local rule, without proving their novelty in every separate watershed analysis.

## Controls and alternatives

Use the exact previous common-panel three-hour release change, holding the local gauge, two-path controls and confidence alternatives. The test retains the total, subtracts the three-hour change of the low-flow contribution and restores that contribution spread uniformly over 3–6 hours. The minimal panel uses just the hold, previous and spread forecasts. It requires fewer sensors. Unit tests compare complete-history and truncated calls. No tuning occurs on any panel.

For an exploratory alternative, the old Gridley cross-section relation estimates finite-step celerity. Use 5 miles as the rough extra distance from [DWR's description](https://water.ca.gov/News/Blog/2023/May-23/Oroville-Update-5-19-2023). Carry that contribution through the published 11,335.6 m lower reach. Compare a simple triangular arrival centered on 4.5 hours, causal variable delay with and without extra spreading, and flow-dependent travel on both reaches. For a change outside the measured discharge limits fall back to 1.5 hours on the upper and 3 hours on the lower reach. Check responses over 16 hourly increments and a separate no-fallback panel. The lower reach's geometry need not describe the low-flow channel. Count all clipping.

## Decision

The six-hour table is primary. Preserve the 12-hour check and daily launches through day 14 separately. Repeat the original thresholds of 10 m³/s and 8% of the larger discharge for directional changes. Require all plan gates including the clock, week, omission and event checks. A single failure rejects a broad claim. Absolute prediction errors may be compared only within a panel. Differences versus holding and versus the previous release model are separate. Holding cannot signal change, so preserve its zero false alarms explicitly. No actual issued NOAA comparison is acquired here. Keep ecological implications separate from hydraulic performance.
