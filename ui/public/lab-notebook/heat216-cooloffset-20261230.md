# Could small sensor offsets reverse the cooling-window result?

[Sturgeon lab notebook](https://tripofisch.com/sturgeon/lab-notebook/heat216-cooloffset-20261230.html) · Bay-Delta water temperature · 2026-12-30 · completed

The rolling estimate retained its average advantage under the tested sustained thermometer offsets. This diagnostic does not establish instrument calibration in the field.

## Question

Does the small forecast advantage over earlier temperature guidance survive plausible independent thermometer offsets, including the donor instruments?

## Method

Shifting initialization alone confuses a possible persistent sensor calibration offset with a physical heating event. A fixed bias changes the measured series before and after issue together. It also alters the control point forecast and any peer contribution from that thermometer.

## Measured

Pair the fixed seven launch windows and exact UTC readings on separate additional and earlier groups of ten and six Delta gauges. The 18,031 and 50,345 observations cover 40 and 39 station-launch pairs. Each station's temperature root mean square error in °C is averaged within its start, then over the seven starts equally. The same sample support applies to channel, point and holding.

Use the shorter of archived water and meteorological support. This reaches hour 334 at six starts or hour 332 on 19 November. The final day is partial. Test day-to-day changes only between actual readings 24 hours apart.

## Results

Registered before comparing these estimates.

For six routine thermometers, all 64 combinations of persistent +0.1°C and −0.1°C shifts were used. Each offset affected its pre-issue point history, holding and verification temperature together. At ten additional thermometers, both local endpoint shifts were included with the same shared donor pattern and a fixed sign across dates.

Before shifting anything, reproduced the earlier channel, holding, matched previous point method and rolling estimate at every gauge and launch. The signs were alternatives for testing only. No recorded measurement or archived physical water was changed.

At the original six the rolling method's full-period mean error stayed between 0.004 and 0.020°C lower than the earlier point method, and between 0.305 and 0.326°C below holding. The additional gauges retained 0.052 to 0.081°C lower average error than the prior method, and 0.248 to 0.271°C below holding.

In the second week the smallest remaining gains over the earlier point methods were 0.029°C at the original sites and 0.059°C at additional sites. These are finite endpoint scenarios, not bounds for arbitrary sensor defects.

## Physics

A persistent thermometer offset shifts its own history and measured outcome together. It can also alter every nearby point forecast using its signal. The test keeps that shared effect coherent across all seven launches.

## Prediction

The mean difference has some robustness to these assumed static offsets. This cannot resolve the sampling uncertainty across dates or infer what field instruments actually did.

## Decision

Retain the observation-offset check with the research evidence. No calibration correction, model promotion or scorecard update is justified.

## Limitations

No independent season, timely water observation receipts, instrument calibration error bounds or timing-matched competitor forecast. Keep every protected period closed.

The ±0.1°C scenarios are illustrative. Constant instrument bias is different from drift, timing errors, fouling or a spatial sampling mismatch. The existing hydraulic and heat restart stays fixed in this conditional comparison.

## Reproduction

Run python -IB tools/validation/heat216_weather_20261230/audit_cooloffset.py from the repository root to recheck the paired evidence. The reconstruction guide lists the earlier archive dependencies and replay commands.

## Record history

- 2026-12-30 · Registered the study before evaluating its new estimates at 2026-12-30T17:32:57.003442+00:00.
- 2026-12-30 · Retain the observation-offset check with the research evidence. No calibration correction, model promotion or scorecard update is justified. Recorded at 2026-12-30T17:34:14.046341+00:00.

[Evidence and original files](https://tripofisch.com/sturgeon/lab-notebook/heat216-cooloffset-20261230.html#evidence) · [Record](https://tripofisch.com/sturgeon/lab-notebook/records/heat216-cooloffset-20261230.json)
