# Does the single-run weather alternative survive incomplete delivery evidence?

[Sturgeon lab notebook](https://tripofisch.com/sturgeon/lab-notebook/heat216-changeissue-20261230.html) · Bay-Delta water temperature · 2026-12-30 · completed

The standalone air and dew driver reproduced all 9,344 quarter hours exactly. None of the seven archives proves delivery of every input at launch.

## Question

Can the mixed-air candidate be reconstructed from issue-time arrays alone while refusing incomplete, stale or late weather?

## Method

The combined regional and persistent air estimate performed better on whole temperature and daily changes in both groups, but some uncertainty intervals still overlap a loss. A mathematical improvement cannot be used when the required fields have not arrived.

## Measured

Seven existing runs, with water and weather forecasts overlapping 334 hours on six and 332 on the last. At 30-minute tolerance there are 753 Sacramento, 748 Stockton, 733 Travis and 334 Rush Ranch air temperature matches. At 15 minutes Sacramento has 752. The daily check uses 94 monitored days with at least four time slots and at least two air stations each.

## Results

Registered before comparing these estimates.

The daily memory fraction calculated from the previous week ranged from zero to 0.920. The issue-time air and saturated dew-point trajectories agreed exactly with the earlier heat replay in all seven cases.

All 126 missing, late, unsupported or uncertain cases were refused. Changing forecast fields after the last bracketing knot had no effect. An explicit archive flag was required for all historical reconstructions.

On 19 November the 333-hour weather knot was already present and was used to interpolate as far as hour 332, the joint limit. No new observations were introduced.

## Physics

The atmosphere calculation requires three separate forecast cells, supported air and dew histories and a weather trajectory that covers the requested interval. Dew point cannot exceed air temperature. A weekly temperature trend is forecast independently of water readings.

## Prediction

Reproduction only establishes that the forecast arrays can be assembled from the specified inputs. The receipt times of the full historical input set remain unknown.

## Decision

Keep this as an offline candidate with explicit refusal on uncertain clocks. The historical option must never count as evidence of operational receipt.

## Limitations

No established timely water receipts, instrumental uncertainty guarantees or timing-matched competitor forecast. Keep every protected period closed.

Travis and Rush Ranch have different observed temperatures and share a model forecast grid cell. These are air temperature errors at reporting sites. Actual late deliveries remain unknown. The same development dates have informed earlier tests.

## Reproduction

Run python -IB tools/validation/heat216_change_20261230/audit_changeissue.py from the repository root to recheck the paired evidence. The reconstruction guide lists the earlier archive dependencies and replay commands.

## Record history

- 2026-12-30 · Registered the study before evaluating its new estimates at 2026-12-30T18:52:53.727815+00:00.
- 2026-12-30 · Keep this as an offline candidate with explicit refusal on uncertain clocks. The historical option must never count as evidence of operational receipt. Recorded at 2026-12-30T18:57:27.890326+00:00.

[Evidence and original files](https://tripofisch.com/sturgeon/lab-notebook/heat216-changeissue-20261230.html#evidence) · [Record](https://tripofisch.com/sturgeon/lab-notebook/records/heat216-changeissue-20261230.json)
