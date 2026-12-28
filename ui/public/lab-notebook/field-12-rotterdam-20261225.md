# Rotterdam · Transport through the Oude Maas

[Sturgeon lab notebook](https://tripofisch.com/sturgeon/lab-notebook/field-12-rotterdam-20261225.html) · Coupling and restart · 2026-12-25 · completed

Deep chloride error fell 3.3% over 17 periods. Peak timing error rose 5.4 minutes.

## Question

Does the tested change improve the depth and timing of salt intrusion at Lekhaven on the comparison periods?

## Method

From the original study report. The replay omitted a second marine route in the regional network. We connected 20.48 km of the Hartel Canal to the Oude Maas and represented the Maeslant and Hartel barrier operations during Storm Pia. We also tested stronger exchange near slack in the bottom layer. The previous model sent too much salt inland during the closure. The revised model then missed a smaller salt pulse.

## Measured

Chloride concentration against measurements at several depths in the Rotterdam waterway. Check the periods and depth exclusions in the report.

## Results

Deep chloride error fell 3.3% over 17 periods. Peak timing error rose 5.4 minutes.

The trial beat the original in 68 of 68 comparisons and the previous replay in 42. Timing was the one failed check. During Storm Pia, deep error fell from 44.0 to 29.3 mg/L but timing MAE rose from 155 to 252 minutes. Across the other 204 peaks, timing improved slightly. Comparing only the barrier change within the revised model, the closure reduced the simulated peak on one tide from 562 to 55 mg/L against 92 observed. The next tide reached 146 mg/L at the gauge and only 54 mg/L in the trial.

The independent water levels improved from 5.19 to 4.80 cm at Botlek and 5.38 to 4.96 cm at Vlaardingen. Harmsenbrug error was 9.72 cm over 16 available periods. No continuous direct flow series at the fork was available for these checks. In May the trial carried a net 251 m³/s of water away from Spijkenisse and a net chloride equivalent of 578 kg/s toward it. In September 2014 water and salt both moved away. These are modeled eight-day averages through the section between the canal and the upstream boundary.

## Physics

The evidence constrains the mechanism only for the stated sites and conditions. Deep chloride error fell 3.3% over 17 periods. Peak timing error rose 5.4 minutes.

## Prediction

This review concerns a historical reconstruction. A result on these dates does not establish skill for forecasts issued in advance.

## Decision

Keep the previous replay.

## Limitations

Retrospective entry. Comparisons share inputs and may reuse dates from preceding work. Only windows explicitly withheld in the source are independent. The color labels in that report belong to its original scorecard.

## Reproduction

Open the attached field report for review 12. Use the Rotterdam row and the corresponding regional section. Follow the listed commands and archived data requirements. The original report identifies the controls.

## Record history

- 2026-12-27 · Retrospective write-up on 27 December 2026 from preserved reports and evidence. The study date identifies the original review. This page was added later and is not evidence of advance registration.

[Evidence and original files](https://tripofisch.com/sturgeon/lab-notebook/field-12-rotterdam-20261225.html#evidence) · [Record](https://tripofisch.com/sturgeon/lab-notebook/records/field-12-rotterdam-20261225.json)
