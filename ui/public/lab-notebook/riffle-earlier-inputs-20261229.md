# Which earlier water records independently test the autumn schedule?

[Sturgeon lab notebook](https://tripofisch.com/sturgeon/lab-notebook/riffle-earlier-inputs-20261229.html) · Independent historical Feather challenge · 2026-12-29 · completed

The earlier temperature records agreed, but missing 2021 flow precluded a full test.

## Question

Can the historical public archives support the same starts and physical pathways?

## Method

Request five adjacent 24-day windows over July 23 through November 20 from CDEC per year. Keep hourly TFB20, FRA25, TAB15 and TAB272, and exact hourly readings from event ORF20 and ORF25. Compare overlapping temperatures and quality flags against existing archives. Preserve receipt times, checksums, source units, original clocks and gaps.

## Measured

Report the 96 starts for each year separately. Require at least 18 hourly readings per day. The public record lists late August 2021 as the start of TFB20 and TAB272. Retain earlier unsupported forecasts as unchanged controls and report those limits.

## Results

All 20 archived public subsets passed timestamp and unit checks. In each year 1,706 overlapping Robinson Riffle comparisons, including repeated hours across source files, agreed in value and quality flag.

The fish barrier series began August 30, 2021. Only 66 of 96 starts had enough information to represent both pathways in 2021, versus 95 in 2022.

## Physics

The missing flow record precluded identifying which path carried any water temperature change before that date.

## Prediction

The 2021 branch coverage missed the 80% requirement.

## Decision

Preserve all starts and keep the fallback visible.

## Limitations

Earlier-year transfer through the same public hatchery objectives, with no fitting. Twenty bounded historical public CDEC queries over July 23 to November 20, 2021 and 2022 only. The thermal archives contain prior lower-river measurements and portions of the riffle record. The ORF outcome and earlier branch transfer are new tests. No access to 2025, no USGS request and no change to operational forecasts. There are no matching full issued air trajectories over these years in our archived inputs.

The original hatchery schedule is a historical scenario. Weather is held steady. The lower-river thermometers and parts of the riffle record had appeared in earlier studies. The uncertainty calibration uses a later summer.

## Reproduction

Run python -B verify_final.py public and follow reproduce.md for the original source archive and reverse-time transfer.

## Record history

- 2026-12-29 · Registered the comparison before evaluation.
- 2026-12-29 · Completed the registered checks and saved the comparisons and research decision. No operational change.

[Evidence and original files](https://tripofisch.com/sturgeon/lab-notebook/riffle-earlier-inputs-20261229.html#evidence) · [Record](https://tripofisch.com/sturgeon/lab-notebook/records/riffle-earlier-inputs-20261229.json)
