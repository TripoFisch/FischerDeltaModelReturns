# How much do repeated forecast dates change the answer?

[Sturgeon lab notebook](https://tripofisch.com/sturgeon/lab-notebook/feather-energy-episode-20261229.html) · Feather heat · 2026-12-29 · completed

Counting each measured date once did not rescue the early-season historical pair.

## Question

Would the same comparison hold if each measured day counted once, or if one two-week episode were removed?

## Method

Preserve the registered calendar. Pair the earlier branch blend in its valid season, held temperature, last daily mean, primary thermal forecast and the frozen analogue combination. Score each launch and observation, equalize measured dates per gauge, then restrict to non-overlapping forecast windows. Repeat leaving each of these windows out. Preserve the late-season upper riffle as a separate test. Show event misses and false alarms and ±0.3°C verification sensitivity on complete 24-hour days.

## Measured

Require gains in daily and week-two error under all three weightings, both years and the one-episode deletions. Require consistent tails and individual gauges and no increase in false calls or missed events. Repeated starts cannot establish independent replication.

## Results

With one vote per gauge-date, early 2024 error increased from 0.757 to 0.824°C and early 2026 from 0.836 to 0.976°C against the earlier branch model.

On three disjoint early fortnights the paired method also lost, at 1.241 against 1.197°C in 2024 and 0.908 against 0.721°C in 2026. Omitting each fortnight in turn kept the overall loss in both years.

## Physics

Overlapping launches repeatedly count the same warm episode. Equal weighting and disjoint windows reveal that dependence.

## Prediction

The fresh late-season four-gauge comparison beat the held daily average in both years, yet the 2026 gain reversed when one fortnight was omitted.

## Decision

Preserve gauge-date and episode scores next to the complete forecast history. No promotion.

## Limitations

Sturgeon 2.1.3 study. Forecasts use only observations through 08 UTC launch and NOAA forecasts from the prior day at 12 UTC with both field and index dated by launch. Preserve effective and reported clocks. Retain earlier physics fits in 2021–22. For these separate alternatives use archived analogues through 2022 only, with daily station records beginning in 2002 and outlet reach data beginning in 2014. Select in 2023. Previously studied 2024 and 2026 observations remain retrospective checks. Freeze before any new August and September Robinson Riffle observations for 2024 and 2026. No 2025 or reserved periods. No change to live forecasts, alerts or biological advice.

Retrospective analysis. No live forecast, alert, fish indicator or public score changed.

## Reproduction

Restore the earlier receipts and matched archived inputs in an isolated workspace. Follow the offline instructions, then run python -B verify_feather.py all with the separate acquisition cache. Without that cache the source links, results and original public-file checksums remain available.

## Record history

- 2026-12-29 · Registered the comparison before evaluation.
- 2026-12-29 · Completed the registered checks and saved the comparisons and research decision. No operational change.

[Evidence and original files](https://tripofisch.com/sturgeon/lab-notebook/feather-energy-episode-20261229.html#evidence) · [Record](https://tripofisch.com/sturgeon/lab-notebook/records/feather-energy-episode-20261229.json)
