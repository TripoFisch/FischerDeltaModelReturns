# Did we reproduce the earlier forecast on the same dates?

[Sturgeon lab notebook](https://tripofisch.com/sturgeon/lab-notebook/afterbay-heat-timing-20261229.html) · Feather reservoir heat transport · 2026-12-29 · completed

The previous forecasts and the main issue clocks reproduced on all 117 starts.

## Question

Can water, branch flows, storage and weather be aligned to the earlier forecast start without learning from later observations?

## Method

Recreate the three existing summers and compare complete issue outputs with the earlier branch model. Test each input with later values masked, require matching archive clocks, count unsupported branch combinations and compare delayed and alternate summer timestamps.

## Measured

Preserve the time checks, archive identity, common valid support and fallback behavior for every launch. Do not use any satellite measurement as a forecast input.

## Results

There were 31, 39 and 37 eligible starting states among 39 starts per year in 2023, 2024 and 2026. The final day had additional restrictions where future projections were unavailable.

The comparison retained 1,638, 1,638 and 1,424 lower Feather station-days on 65, 65 and 64 distinct target dates respectively. The forecast inputs matched those reconstructed after removing later measurements.

## Physics

A temperature estimate for a branch is unstable at small discharge or when releases do not add to the recorded total.

## Prediction

The timing test preserves the comparison's historical cutoff. It cannot establish what had actually arrived at a forecasting desk.

## Decision

Retain the source checks and leave unsupported forecasts unchanged.

## Limitations

Historical forecast reconstruction using the earlier California release and temperature archives, NOAA GEFS control air and 39 launches in each of 2023, 2024 and 2026. Dates and known warm days have been studied. Satellite evidence informs the physical hypothesis only. No image, future reading, year-specific tuning, 2025 data or held-back date enters a predictor. The stations cannot establish actual storage geometry, exchange, inlet or discharge temperature, management action or animal response. Local research only.

Calibration and transfer dates were previously reviewed. Model storage and heat fluxes are idealized. A comparison on calendar days cannot verify real-time observation delivery, release depth or biological effects.

## Reproduction

Run python -B verify_final.py public to check the evidence. See reproduce.md for the offline numerical checks.

## Record history

- 2026-12-29 · Registered the comparison before evaluation.
- 2026-12-29 · Completed the registered checks and saved the comparisons and research decision. No operational change.

[Evidence and original files](https://tripofisch.com/sturgeon/lab-notebook/afterbay-heat-timing-20261229.html#evidence) · [Record](https://tripofisch.com/sturgeon/lab-notebook/records/afterbay-heat-timing-20261229.json)
