# Does a warm river respond to more than the forecast average air temperature?

[Sturgeon lab notebook](https://tripofisch.com/sturgeon/lab-notebook/thermal-weeks-forcing-20261229.html) · Seven-day maximum temperature · 2026-12-29 · completed

Changing the water swing with forecast air range helped one summer and hurt the other.

## Question

Can varying the daily swing with air range or water flow improve the expected high?

## Method

Use only archived initialized regional GEFS range and prior flow forecasts. Scale the median recent diurnal excess by square-root air-range ratio, square-root discharge ratio and both. Limit changes and isolate riffle without a flow partner. Compare to an air-only and a historical-only control. Treat air range as a proxy, with no measured sunlight or future river discharge supplied.

## Measured

Require improved equal-site seven-day peak-average root mean square error across both check years, no more false alarms or misses in any supported primary index, no widespread site loss and stable timing, support and uncertainty checks. No release on these previously examined dates. No comparison to an independently issued water forecast is available.

## Results

The air-range adjustment produced 0.591°C error in 2024 and 0.556°C in 2026 against 0.565°C and 0.613°C for the original cycle.

Flow adjustment alone gave 0.603°C and 0.598°C. Combining it with air range gave 0.605°C and 0.556°C.

## Physics

Three forecast air temperatures are a limited proxy for solar heating. Flow at the nearest river gauge can differ from local channel velocity or depth.

## Prediction

Neither weather nor combined scaling passed the two-year rule. The nearest river-flow proxy was deliberately left out at Robinson Riffle.

## Decision

Reject these forcing adjustments pending a direct measure of cloud, radiation or local flow.

## Limitations

Study of previous research forecasts and new post-processing using archived air forecasts and observed histories. These dates are already studied. Use 39 launches from late May through mid-July per summer, 2023 development and 2024 then 2026 blocked checks. No 2025. Standard-time hourly days end at 08 UTC. Use antecedents only through the issue stamp. No fresh blind benchmark, live warning or inference of fish presence or survival. Station temperature can differ from actual exposure.

These are overlapping replays from already studied dates. The meter readings lack publication-time snapshots and may miss a peak between hours. The temperature indices do not directly measure a fish response.

## Reproduction

Check the public evidence with python -B verify_final.py public. Use reproduce.md to replay from the earlier water archives and issued weather records.

## Record history

- 2026-12-29 · Registered the comparison before evaluation.
- 2026-12-29 · Completed the registered checks and saved the comparisons and research decision. No operational change.

[Evidence and original files](https://tripofisch.com/sturgeon/lab-notebook/thermal-weeks-forcing-20261229.html#evidence) · [Record](https://tripofisch.com/sturgeon/lab-notebook/records/thermal-weeks-forcing-20261229.json)
