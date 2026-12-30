# Should a forecast cold or warm spell persist in the air trajectory?

[Sturgeon lab notebook](https://tripofisch.com/sturgeon/lab-notebook/heat216-changeaccum-20261230.html) · Bay-Delta water temperature · 2026-12-30 · completed

An air estimate that remembers recent changes cut late-week error. It scored worse over the full period than the two-forecast mean.

## Question

Does carrying a forecast temperature change from one day to the next avoid losing sustained heat events?

## Method

The previous daily-change driver added the forecast increment only to a repeated local cycle. It can give an unchanged warm day the same air as an unchanged cold day, even though they deliver different heat. Regional water change errors followed same-day air departures in the development panel.

## Measured

Seven existing runs, with water and weather forecasts overlapping 334 hours on six and 332 on the last. At 30-minute tolerance there are 753 Sacramento, 748 Stockton, 733 Travis and 334 Rush Ranch air temperature matches. At 15 minutes Sacramento has 752. The daily check uses 94 monitored days with at least four time slots and at least two air stations each.

## Results

Registered before comparing these estimates.

With 30-minute matches, carrying a fraction learned from the previous week gave 3.901°C across stations versus 3.711°C for the equal pair and 4.114°C for regional air. It beat both on two of seven launches.

For the later week it reached 4.066°C, versus 4.318°C for the pair. The daily signed regional error was 2.857°C versus 2.886°C. Both trials won four launches. Tightening the clock to 15 minutes preserved these signs.

Carrying every change in full gave 4.143°C overall. The three-day option missed by 3.947°C.

## Physics

The air recurrence allows a forecast temperature change to persist. The seven-day estimate can be noisy, and a warm spell can be followed by an entirely different weather regime.

## Prediction

There is enough late evidence for a controlled heat-budget replay on these dates. The temperature series at weather stations did not meet the broad safeguards.

## Decision

Retain this as a forcing sensitivity and replay against the prior pair. Do not change the operational air inputs.

## Limitations

No established timely water receipts, instrumental uncertainty guarantees or timing-matched competitor forecast. Keep every protected period closed.

Travis and Rush Ranch have different observed temperatures and share a model forecast grid cell. These are air temperature errors at reporting sites. Actual late deliveries remain unknown. The same development dates have informed earlier tests.

## Reproduction

Run python -IB tools/validation/heat216_change_20261230/audit_changeaccum.py from the repository root to recheck the paired evidence. The reconstruction guide lists the earlier archive dependencies and replay commands.

## Record history

- 2026-12-30 · Registered the study before evaluating its new estimates at 2026-12-30T18:41:32.230012+00:00.
- 2026-12-30 · Retain this as a forcing sensitivity and replay against the prior pair. Do not change the operational air inputs. Recorded at 2026-12-30T18:43:54.967316+00:00.

[Evidence and original files](https://tripofisch.com/sturgeon/lab-notebook/heat216-changeaccum-20261230.html#evidence) · [Record](https://tripofisch.com/sturgeon/lab-notebook/records/heat216-changeaccum-20261230.json)
