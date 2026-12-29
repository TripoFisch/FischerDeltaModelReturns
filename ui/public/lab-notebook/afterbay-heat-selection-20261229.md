# Can the 2023 summer identify a portable heat treatment?

[Sturgeon lab notebook](https://tripofisch.com/sturgeon/lab-notebook/afterbay-heat-selection-20261229.html) · Feather reservoir heat transport · 2026-12-29 · completed

The 2023 ranking kept the earlier model after 52 changed pathways and two earlier controls.

## Question

Do leading candidates in the first season also improve both later seasons?

## Method

Choose by the mean of full-fortnight and final-day error ratios for FTA and for the three lower Feather meters on the 2023 launches. Include retaining the old model, prefer that on ties, and freeze all methods before scoring 2024 and 2026. Retain the strongest changed 2023 method separately in case the baseline wins. Score every candidate and both persistence measures. Separate days one, seven, fourteen, week two, equally weighted stations and distinct verification dates.

## Measured

Require improvement in full and final-day root mean square error at FTA and across the three lower Feather sites, no worsening in the nine-site aggregate, no site more than 0.05°C worse and no additional weekly warm misses or false alarms in each later summer. Retain timing, coverage and uncertainty checks. Gains on reviewed dates alone require a new test before deployment.

## Results

The strongest changed candidate held the initial flow fractions and added the difference under strong vertical exchange. Its 2023 mean error ratio was 1.0021 against 1.0000 for no change.

At FTA its daily error rose from 0.8127 to 0.8147°C in 2024. Final-day error rose from 0.9656 to 0.9661°C in 2026.

## Physics

A pathway can retain the right amount of heat in one state of the reservoir and release it too early or too late in another.

## Prediction

No candidate selected before seeing the later seasons surpassed the original on both temperature and warnings.

## Decision

Retain the prior forecast. The promising alternatives require new evaluation.

## Limitations

Historical forecast reconstruction using the earlier California release and temperature archives, NOAA GEFS control air and 39 launches in each of 2023, 2024 and 2026. Dates and known warm days have been studied. Satellite evidence informs the physical hypothesis only. No image, future reading, year-specific tuning, 2025 data or held-back date enters a predictor. The stations cannot establish actual storage geometry, exchange, inlet or discharge temperature, management action or animal response. Local research only.

Calibration and transfer dates were previously reviewed. Model storage and heat fluxes are idealized. A comparison on calendar days cannot verify real-time observation delivery, release depth or biological effects.

## Reproduction

Run python -B verify_final.py public to check the evidence. See reproduce.md for the offline numerical checks.

## Record history

- 2026-12-29 · Registered the comparison before evaluation.
- 2026-12-29 · Completed the registered checks and saved the comparisons and research decision. No operational change.

[Evidence and original files](https://tripofisch.com/sturgeon/lab-notebook/afterbay-heat-selection-20261229.html#evidence) · [Record](https://tripofisch.com/sturgeon/lab-notebook/records/afterbay-heat-selection-20261229.json)
