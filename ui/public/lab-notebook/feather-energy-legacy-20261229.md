# Can two decades of river measurements support a fair summer comparison?

[Sturgeon lab notebook](https://tripofisch.com/sturgeon/lab-notebook/feather-energy-legacy-20261229.html) · Feather heat · 2026-12-29 · completed

The older daily labels could be aligned to hourly means on both overlapping summers.

## Question

Are the earlier daily riffle labels and measured flow and storage comparable with the hourly records used at launch?

## Method

Read historical summer CDEC FRA25, ORO15 and THA85 daily labels from 2002 through 2022, plus event-based FOW25 for 2014 through 2020. Compare ±1 day and both summer-hour interpretations against hourly measurements using 2021 and 2022 only. Use a date alignment only for historical analogues. Retain every raw timestamp, invalid value count, quality flag and unsupported year. Keep all targets at the original clock. Do not infer when a daily measurement would have been available at launch.

## Measured

Require a unique empirical best daily alignment within the two overlap years or disclose and restrict the input. Keep historical and forecast measurements separate. Do not treat aggregate and hourly products from the same thermometer as independent instruments.

## Results

At Robinson Riffle the nominal date gave 0.029°C RMS disagreement in both 2021 and 2022. One-day alternatives gave 0.451 to 0.520°C.

The same day won separately for storage and release. Nominal release disagreement still reached 6.179 m³/s in 2021 and 0.711 in 2022.

## Physics

Daily records describe a different sampling interval from a live hourly reading. A good average match does not guarantee a release time.

## Prediction

The older observations support a historical scenario catalogue only. They never supply the launch measurement.

## Decision

Retain date alignment for historical examples. Keep current observations on their original hourly clock.

## Limitations

Sturgeon 2.1.3 study. Forecasts use only observations through 08 UTC launch and NOAA forecasts from the prior day at 12 UTC with both field and index dated by launch. Preserve effective and reported clocks. Retain earlier physics fits in 2021–22. For these separate alternatives use archived analogues through 2022 only, with daily station records beginning in 2002 and outlet reach data beginning in 2014. Select in 2023. Previously studied 2024 and 2026 observations remain retrospective checks. Freeze before any new August and September Robinson Riffle observations for 2024 and 2026. No 2025 or reserved periods. No change to live forecasts, alerts or biological advice.

Retrospective analysis. No live forecast, alert, fish indicator or public score changed.

## Reproduction

Restore the earlier receipts and matched archived inputs in an isolated workspace. Follow the offline instructions, then run python -B verify_feather.py all with the separate acquisition cache. Without that cache the source links, results and original public-file checksums remain available.

## Record history

- 2026-12-29 · Registered the comparison before evaluation.
- 2026-12-29 · Completed the registered checks and saved the comparisons and research decision. No operational change.

[Evidence and original files](https://tripofisch.com/sturgeon/lab-notebook/feather-energy-legacy-20261229.html#evidence) · [Record](https://tripofisch.com/sturgeon/lab-notebook/records/feather-energy-legacy-20261229.json)
