# Does a delayed thermal input help in two older summers?

[Sturgeon lab notebook](https://tripofisch.com/sturgeon/lab-notebook/riffle-earlier-branches-20261229.html) · Independent historical Feather challenge · 2026-12-29 · completed

Storage did not reliably improve the earlier lower-river forecasts.

## Question

Does the 2023 choice improve predictions after the Afterbay return under a simpler baseline?

## Method

Reuse one mixed volume plus the direct path at FTA, half the increment at FOW and GRL. Start from each station's earlier daily average. Compare calendar-only direct transfer, held water, step through two volumes, nominal direct-to-objective, limited ramps and reversed change. Keep closure limits and the fallback forecast where support is absent.

## Measured

Primary at ORF and FRA is the three-day limited anticipatory response. Downstream use the unchanged scheduled step through one mixed volume and direct flow chosen in 2023. Compare all 14 leads and day 14 separately. Require each to beat holding the final daily mean, the historical objective itself and the simple calendar change at the upstream gauges, and both persistence and the same calendar without storage at the lower three stations in both years. No increase in six-hour missed or false calls at the riffle. Require at least 80% coverage at each site and no station damage over 0.05°C. Missing coverage precludes promotion. These earlier tests use a simpler weather control and give no basis to deploy.

## Results

At FTA, FOW and Gridley combined, 2021 daily error changed from 1.146°C holding the initial day to 1.141°C with the direct path alone or both paths. The last hourly reading had 1.117°C error.

In 2022, all-lead error rose from 1.111 to 1.123°C with one storage volume. Two volumes gave 1.117°C and reversing the change 1.185°C. The direct-path and one-volume day-14 errors were 1.656 and 1.659°C.

## Physics

The response is sensitive to the incoming change and the initial flow assumptions.

## Prediction

Neither earlier summer consistently beat holding the latest reading.

## Decision

Keep the current upstream and downstream rules unchanged.

## Limitations

Earlier-year transfer through the same public hatchery objectives, with no fitting. Twenty bounded historical public CDEC queries over July 23 to November 20, 2021 and 2022 only. The thermal archives contain prior lower-river measurements and portions of the riffle record. The ORF outcome and earlier branch transfer are new tests. No access to 2025, no USGS request and no change to operational forecasts. There are no matching full issued air trajectories over these years in our archived inputs.

The original hatchery schedule is a historical scenario. Weather is held steady. The lower-river thermometers and parts of the riffle record had appeared in earlier studies. The uncertainty calibration uses a later summer.

## Reproduction

Run python -B verify_final.py public and follow reproduce.md for the original source archive and reverse-time transfer.

## Record history

- 2026-12-29 · Registered the comparison before evaluation.
- 2026-12-29 · Completed the registered checks and saved the comparisons and research decision. No operational change.

[Evidence and original files](https://tripofisch.com/sturgeon/lab-notebook/riffle-earlier-branches-20261229.html#evidence) · [Record](https://tripofisch.com/sturgeon/lab-notebook/records/riffle-earlier-branches-20261229.json)
