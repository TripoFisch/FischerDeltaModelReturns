# Is the useful correction a difference between heat models?

[Sturgeon lab notebook](https://tripofisch.com/sturgeon/lab-notebook/afterbay-heat-contrast-20261229.html) · Feather reservoir heat transport · 2026-12-29 · completed

The difference between serial and single-pool pathways improved both later summers in five configurations.

## Question

Can a change in heat pathway improve an existing forecast without replacing its total air response?

## Method

Add only the difference from a one-pool simulation to the existing model. Compare a direct mixed outlet forecast, a half blend and the physical difference. Give downstream stations half of the change under every candidate. Keep the same observed-day baseline where a branch is unsupported. Check the role of keeping the discharge fraction vs preserving the low-flow branch.

## Measured

Require improvement in full and final-day root mean square error at FTA and across the three lower Feather sites, no worsening in the nine-site aggregate, no site more than 0.05°C worse and no additional weekly warm misses or false alarms in each later summer. Retain timing, coverage and uncertainty checks. Gains on reviewed dates alone require a new test before deployment.

## Results

With one third of the volume in the northern pool, adding just the pathway difference reduced three-station daily error from 0.8088 to 0.7697°C in 2024 and 0.7821 to 0.7807°C in 2026. Day-14 error also fell in both years.

The same candidate raised 2023 daily error from 1.4213 to 1.4307°C. Across nine stations the later-year daily errors fell from 0.6617 to 0.6459°C and 0.6226 to 0.6220°C.

## Physics

The difference targets how quickly changing air and flow affect water passing through a constriction. It leaves much of the earlier estimate intact.

## Prediction

Five similar differences passed the later daily temperature checks. None passed all exposure checks or earned selection in 2023.

## Decision

Keep the mechanism as a hypothesis and freeze a separate seasonal comparison.

## Limitations

Historical forecast reconstruction using the earlier California release and temperature archives, NOAA GEFS control air and 39 launches in each of 2023, 2024 and 2026. Dates and known warm days have been studied. Satellite evidence informs the physical hypothesis only. No image, future reading, year-specific tuning, 2025 data or held-back date enters a predictor. The stations cannot establish actual storage geometry, exchange, inlet or discharge temperature, management action or animal response. Local research only.

Calibration and transfer dates were previously reviewed. Model storage and heat fluxes are idealized. A comparison on calendar days cannot verify real-time observation delivery, release depth or biological effects.

## Reproduction

Run python -B verify_final.py public to check the evidence. See reproduce.md for the offline numerical checks.

## Record history

- 2026-12-29 · Registered the comparison before evaluation.
- 2026-12-29 · Completed the registered checks and saved the comparisons and research decision. No operational change.

[Evidence and original files](https://tripofisch.com/sturgeon/lab-notebook/afterbay-heat-contrast-20261229.html#evidence) · [Record](https://tripofisch.com/sturgeon/lab-notebook/records/afterbay-heat-contrast-20261229.json)
