# What happens to forecasts of exactly the same low water as the date approaches?

[Sturgeon lab notebook](https://tripofisch.com/sturgeon/lab-notebook/china-camp-ages-20261231.html) · Forecast verification · 2026-12-31 · completed

For 42 of 43 identical low-water readings, the forecast issued one or two days out beat the one issued three to seven days out on temperature. Forecast age matters even when the clocks match.

## Question

Does the apparent second-week heat and salt problem at China Camp survive comparison on identical clocks?

## Method

Match the paired water study on source, site, reach, target, measurement time, temperature and salt. Use only complete issues from the same verification archive. At each target keep one forecast in each age group, closest to 24, 120 and 252 hours for days 1–2, 3–7 and 8–14 respectively. Break ties toward the earlier publication. If several targets match a reading, prefer the closest. Do not interpolate or substitute an observation. Compare the early group separately with each later group, then all three together. Check the subset made with the same version tuple.

Use the previous study's fixed low and high sensor-depth limits of 1.0 m and 1.8 m. Measurement depth is for diagnosis only. If at least twenty distinct observations span three dates in each depth group and the older forecast error is larger there, carry the age hypothesis forward. Count improvements and paired shifts in signed and absolute temperature and salt error. Do not infer that different issues are independent.

## Measured

Common targets and observation days, signed error, RMSE, absolute error changes and low-water hit counts.

## Results

For days 1–2 versus 3–7, each depth extreme supplied 43 distinct readings over 12 dates. At low water the fresher run cut temperature RMSE from 3.415 to 0.767 °C and salt RMSE from 3.323 to 2.641 PSU. The older temperature average was 3.152 °C too warm.

High water improved from 1.578 to 1.231 °C but salinity worsened slightly, from 1.318 to 1.344 PSU. Each forecast was evaluated against the exact same instrument reading as its counterpart.

Only 21 low and 17 high readings overlapped between days 1–2 and 8–14. The high group falls below the registered count requirement. Just 55 readings covered all three horizons. None did so under a single code, region and calibration version.

## Physics

Low water exposes a large lead-time effect. Sampling alone cannot explain the difference in this archive, but the forecasts span multiple versions.

## Prediction

A comparison within one version covered just three low and three high readings at days 1–2 versus 3–7. A version-independent effect remains unproven.

## Decision

Inspect the treatment of water temperature and salt at the end of the source forecast. Require the same inputs when testing alternatives.

## Limitations

Late targets are sampled much less often. The dates in common can differ from the full score, and the same forecast can cover many readings.

## Reproduction

Run python tools/validation/china_camp_ages_20261231/ages.py STORE SCQC1.ocean OUTPUT.json with the 31 December archive and exact source checksum in the depth study. Result keys 0, 1 and 2 denote days 1–2, 3–7 and 8–14.

## Record history

- 2026-12-31 · Recorded the comparison, prior inputs and decision criteria before evaluating outcomes.
- 2026-12-31 · Separated common readings from sampled lead averages. Retained the small same-version results without a claim of attribution.

[Evidence and original files](https://tripofisch.com/sturgeon/lab-notebook/china-camp-ages-20261231.html#evidence) · [Record](https://tripofisch.com/sturgeon/lab-notebook/records/china-camp-ages-20261231.json)
