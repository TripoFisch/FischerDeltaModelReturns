# Should the temperature forecast switch air scenarios as the water loses its starting heat?

[Sturgeon lab notebook](https://tripofisch.com/sturgeon/lab-notebook/heat216-changeblend-20261230.html) · Bay-Delta water temperature · 2026-12-30 · completed

Retaining some of the original weather until the water equilibrated helped daily temperature changes. It lost part of the temperature gain at the newer gauges.

## Question

Can a gradual shift between forecasts keep the paired level improvement and the earlier daily response?

## Method

The amount of starting heat retained by the modeled water decays with surface heat-loss slope divided by its heat capacity per unit area. In the early stages one air solution may retain local history, whereas later a spatially averaged weather estimate could be less sensitive to long-lived air bias.

## Measured

Recheck the seven historical 2026 launches through 334 hours at the first six and 332 on 19 November. The original six gauges supplied 50,345 readings and 46,089 exact 24-hour pairs. The added ten supplied 18,031 readings and 16,612 pairs. Five further gauges with 12,884 readings are reported separately.

## Results

Registered before comparing these estimates.

At the original six, fresh error reached 0.5063°C for temperatures and 0.2448°C for changes, versus 0.5066 and 0.2471°C with both new air forecasts alone. At the newer ten it reached 0.6786°C and 0.3516°C, versus 0.6740 and 0.3531°C.

Retaining the original driver too long increased week-two error at both groups. At the ten gauges with four-hour delays the level missed by 0.7026°C and changes by 0.3510°C. Reversing the blend increased the fresh level error to 0.6912°C.

A one-day switch gave 0.5061 and 0.6737°C on fresh levels but 0.3531°C on daily changes in the ten-gauge group. Leaving out one launch or gauge could erase the daily-change advantage.

## Physics

A local heat-loss derivative gives a physically meaningful scale for the water response. It cannot tell us how air forecast skill changes with lead time. The test averaged thermometer predictions and separately averaged water at the same weights.

## Prediction

A slight change improvement in the two groups was offset by poorer second-week forecasts. The original six reached six joint wins on fresh reports and seven with delays. The ten reached five at both cutoffs.

## Decision

Reject the switch as a replacement. Trace the atmospheric contribution and test whether changing the arrival of the thermal signal can improve both targets.

## Limitations

No established timely water receipts, instrumental uncertainty guarantees or timing-matched competitor forecast. Keep every protected period closed.

The complete subset of additional thermometers has only five gauges. Their repeated observations within a forecast are correlated. Treat the difference of two gauge readings as another uncertain measurement. Tiny numerical differences can be much smaller than sensor uncertainty.

## Reproduction

Run python -IB tools/validation/heat216_change_20261230/audit_changeblend.py from the repository root to recheck the paired evidence. The reconstruction guide lists the earlier archive dependencies and replay commands.

## Record history

- 2026-12-30 · Registered the study before evaluating its new estimates at 2026-12-30T18:34:38.684158+00:00.
- 2026-12-30 · Reject the switch as a replacement. Trace the atmospheric contribution and test whether changing the arrival of the thermal signal can improve both targets. Recorded at 2026-12-30T18:38:51.282622+00:00.

[Evidence and original files](https://tripofisch.com/sturgeon/lab-notebook/heat216-changeblend-20261230.html#evidence) · [Record](https://tripofisch.com/sturgeon/lab-notebook/records/heat216-changeblend-20261230.json)
