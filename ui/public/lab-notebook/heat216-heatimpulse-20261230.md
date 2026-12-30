# Can we transfer absorbed heat instead of temperature?

[Sturgeon lab notebook](https://tripofisch.com/sturgeon/lab-notebook/heat216-heatimpulse-20261230.html) · Bay-Delta water temperature · 2026-12-30 · completed

Borrowing changes one step at a time beat a guessed depth correction. It still lost too often to holding or the unadjusted water channel.

## Question

Can the surface heat budget at reference sites recover a regional forcing and predict an independent site's slow response under its own heat capacity?

## Method

A one-degree temperature change over deep water represents more heat than the same change over shallow water. Treating the median temperature change as a universal water signal ignores both that capacity and the atmospheric cooling rate. But inferring a flux from a temperature change can confuse transported water with local heat and amplify small residuals.

## Measured

Pair the fixed seven launch windows and exact UTC readings on separate additional and earlier groups of ten and six Delta gauges. The 18,031 and 50,345 observations cover 40 and 39 station-launch pairs. Each station's temperature root mean square error in °C is averaged within its start, then over the seven starts equally. The same sample support applies to channel, point and holding.

Use the shorter of archived water and meteorological support. This reaches hour 334 at six starts or hour 332 on 19 November. The final day is partial. Test day-to-day changes only between actual readings 24 hours apart.

## Results

Registered before comparing these estimates.

On the additional instruments, the full-depth reconstruction gave 0.786°C. The one-metre surface hypothesis gave 0.788°C. Transferring temperature increments with local cooling gave 0.779°C. The earlier damped point method gave 0.789°C, water 0.979°C and holding 0.983°C.

The three methods beat water and holding on three starts and seven of the ten gauges. Week-two errors were 0.918°C, 0.934°C and 0.920°C. Daily changes and launch consistency limited confidence.

On the original six, error ranged from 0.575°C to 0.589°C, still above the earlier point comparison of 0.542°C. The inferred full-depth energy source peaked near 171 W/m². Reintegrating each inferred source reproduced its input trajectory within 1e-10°C.

## Physics

A measured change can involve lateral water exchange as well as heating. Inferring the flux needed for the entire water column folds those mechanisms into one estimated source. Algebraic closure does not establish that the apparent flux occurred.

## Prediction

The simpler incremental signal reduced average error, but launch variation and performance at the original sites prevent use as a general replacement.

## Decision

Reject universal full-depth reconstruction. Carry the incremental signal into a separate test of delayed and local daily behavior.

## Limitations

No independent season, timely water observation receipts, instrument calibration error bounds or timing-matched competitor forecast. Keep every protected period closed.

A top metre is a sensitivity test, not a measured mixing depth.

## Reproduction

Run python -IB tools/validation/heat216_weather_20261230/audit_heatimpulse.py from the repository root to recheck the paired evidence. The reconstruction guide lists the earlier archive dependencies and replay commands.

## Record history

- 2026-12-30 · Registered the study before evaluating its new estimates at 2026-12-30T17:06:48.265208+00:00.
- 2026-12-30 · Reject universal full-depth reconstruction. Carry the incremental signal into a separate test of delayed and local daily behavior. Recorded at 2026-12-30T17:22:46.862381+00:00.

[Evidence and original files](https://tripofisch.com/sturgeon/lab-notebook/heat216-heatimpulse-20261230.html#evidence) · [Record](https://tripofisch.com/sturgeon/lab-notebook/records/heat216-heatimpulse-20261230.json)
