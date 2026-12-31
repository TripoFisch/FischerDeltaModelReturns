# How often do issued Bay forecasts miss the water conditions used in the green sturgeon screen?

[Sturgeon lab notebook](https://tripofisch.com/sturgeon/lab-notebook/bay-water-windows-20261231.html) · Forecast verification · 2026-12-31 · completed

China Camp missed 126 measured water windows and forecast 863 extra ones. The difference came from temperature. Salinity never crossed the edge of the screen.

## Question

When two instruments report together, do the predicted and measured waters fall on the same side of the existing temperature and salinity limits?

## Method

Use the frozen 00 UTC December 31 archive and the operational scoring rules. Pair measured temperature and salinity only at the same source, site, reach, issue, target and observation time. The primary group requires both series to cover all 14 forecast days and have aged 14 days. Report incomplete issues separately. Count the earliest paired issue per observation time as an overlap sensitivity. Compare joint agreement with the two single-variable indicators and count misses and false flags against measured conditions by station and lead day. Recount after excluding observations within 0.5 degrees Celsius or 0.5 PSU of a threshold as a sensitivity only. Those margins come from the existing display bands and are not instrument specifications. Do not change the ranges, fish model or a public warning. Never interpret water agreement as evidence of fish presence, safety or absence.

## Measured

Counts inside and outside both ranges, missed water windows, false flags and the individual contributions from temperature and salinity.

## Results

Across 24 mature issues the two Bay stations supplied 4,518 matched forecasts, including at least one observation on every forecast day. At Pier 15 every pair was inside both ranges, so it could not test a crossing.

At China Camp, 842 of 968 measured windows were captured (87%). In 863 of 1,289 cases outside the ranges the forecast still indicated a window (67%). Away from the half-unit margins, 70 misses and 604 extra windows remained there.

Across both stations and using the earliest issue for each of 1,038 distinct station readings, 30 misses and 214 extra windows remained. The complete day 14 sample had 5 misses and 35 extra windows in 158 pairs.

The partial group added just 10 paired forecasts per Delta marsh station. Neither First nor Second Mallard has enough joint coverage for a two-week result.

## Physics

The temperature crossing, by itself, accounted for every disagreement. A successful salinity classification in this window says little about the predicted salt concentration.

## Prediction

The forecasts overstate time in the measured temperature range at China Camp. At Pier 15 no threshold crossing was available to test.

## Decision

Check the temperature error in shallow water against earlier issued errors and deeper stations. Leave protection settings unchanged.

## Limitations

Water measurements cannot establish animal presence or absence. A shared station and clock do not prove the sensors share a depth.

These counts cover water inside 11.9–21.9 °C and 0–32.1 PSU. Neither station tested the salinity limits. These are overlapping forecasts in December with many more readings on days one and two.

## Reproduction

At the repository root, with the runner installed, execute python tools/validation/bay_water_windows_20261231/paired.py STORE OUTPUT.json against the private 31 December verification snapshot. STORE holds fdmr.sqlite and ledger/. Then run pytest on test_paired.py.

## Record history

- 2026-12-31 · Specified the observation, issue and coverage requirements before tabulating outcomes.
- 2026-12-31 · Checked paired outcomes and four synthetic matching tests. Identified a temperature error for further experiments.

[Evidence and original files](https://tripofisch.com/sturgeon/lab-notebook/bay-water-windows-20261231.html#evidence) · [Record](https://tripofisch.com/sturgeon/lab-notebook/records/bay-water-windows-20261231.json)
