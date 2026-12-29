# Does water that stays in the north change what flows out of Liberty Island?

[Sturgeon lab notebook](https://tripofisch.com/sturgeon/lab-notebook/liberty-residence-20261228.html) · Bay-Delta river hydraulics · 2026-12-28 · completed

A slowly mixing northern pocket improved five of six Cache Slough replays.

## Question

Can a slowly mixing northern pocket change the salt signal at Cache Slough without changing the volume of water that moves on each tide?

## Method

Use the north half of the mapped pool extent and its submerged terrain below the local mean lower low water reference as a fixed inventory. Leave the rest mobile. Split with equal salinity at issue and retain the original opening and hydraulic forcing. Sweep no parameters. Test symmetric exchange of the northern volume once per 25 days, once per five days, or exchange driven by the actual volume displaced on each five-minute step. Use exact two-box mixing, budget both masses and compare an unsplit control. The times are scenarios motivated by the CDFW management plan, not calibrations or observed rates. Gate as for liberty-release on the same data and require a majority of Cache Slough wins with lower median whole RMSE, MAE and second-week RMSE.

## Measured

Reject any drawdown into the northern store, change in water, negative tracer, positive mass creation or zero response. A candidate with insufficient real opening data stays experimental. Use the 1e-6 whole-network mass tolerance and a 1e-12 local mixing tolerance. Rerun every geometry surviving the screening checks across six dates. Keep forcing and observation masks fixed. Check finite nonnegative tracer and relative transport residual below 1e-6. Reject any supported conductivity RMSE loss above 5 percent on any of seven intervals, fewer wins against holding for all or excluded gauges, or higher mean or median paired percentage RMSE on whole or week two. Use 24 or more readings and compare all 43 stations. Require no discharge RMSE loss above 5 percent at the four sites or more than 15 minutes worse median reversal timing. No tuning to failed windows.

## Results

Separating 1.679 million m³ lowered median full-run conductivity error by 0.52% and second-week error by 0.67% in the 25-day case. October 3 lost 0.45%. The five-day case gained 0.25% overall at the site. A displacement-driven exchange won once.

Mean relative error across 233 pairs fell 0.0093% in the slow case. Among 48 pairs at sites excluded from initialization it rose 0.00016%. Holding wins stayed at 96 of 231.

## Physics

Two volumes exchanged tracer conservatively. Neither a northern boundary nor a mixing rate has been measured at this resolution.

## Prediction

The tiny adverse change at excluded gauges fails the registered screen. Its physical significance is unproven.

## Decision

Keep the method available for research. Request independent opening and residence evidence before any adoption.

## Limitations

Sturgeon 2.1.3 d4fb95ab plus the earlier guarded Delta restart (research_start.initialize, notebook manifest 84ed5c45). Use all six previous development starts in 2026, August 19, September 3, October 3 and 18 and November 2 at 08 UTC for 336 hours, November 19 at 12 UTC for 332. Use the same issue cutoff, physical clocks and eight stations excluded from the restart. Historical boundaries can be reconstructed after issue. No new real-time skill claims. Do not open the protected reserve. No production change.

These six development dates have been examined before. Apparent gains are descriptive. Sensor locations and provisional readings have uncertainty. No change was deployed.

## Reproduction

Use reproduce.md and receipts.json for the six starts and matching hashes. Recheck the saved comparisons in matched.md. Full numerical runs require the original private packages. The production runner is unnecessary.

## Record history

- 2026-12-28 · Registered before evaluating the new candidate.
- 2026-12-28 · Completed the registered checks on the research guest. Keep the method available for research. Request independent opening and residence evidence before any adoption.

[Evidence and original files](https://tripofisch.com/sturgeon/lab-notebook/liberty-residence-20261228.html#evidence) · [Record](https://tripofisch.com/sturgeon/lab-notebook/records/liberty-residence-20261228.json)
