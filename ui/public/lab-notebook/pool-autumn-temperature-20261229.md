# Do two travel paths improve temperature in the cold season?

[Sturgeon lab notebook](https://tripofisch.com/sturgeon/lab-notebook/pool-autumn-temperature-20261229.html) · Cool-season water quality · 2026-12-29 · completed

The two-path method cut 12-hour temperature error by 17% and 11% on new periods. It did not pass every short-lead check.

## Question

On independent autumn dates does the earlier two-path model improve the first twelve hours at WQ4?

## Method

Freeze the seven- and 15.8-hour bulk arrivals, linear transition at leads three to eight, 48-hour history and all prior controls. Compare to earlier direct shear transport, individual paths, matched controls and clock checks, including day 14 and disjoint starts.

## Measured

Freeze the two-path temperature and upstream oxygen pulse from the earlier study. At each site and period evaluate against holding, repeating the previous daily mean and repeating the cycle. Require lower RMSE and MAE than each at hours 1–6 and 7–12 for both years, including a withheld hour and the alternate clock. For an operational result also require lower daily and day-14 error, full support, enough positive and negative events and no extra missed or false calls. Missing data and failures must remain visible. Exploratory alternatives do not replace failed tests.

## Results

In the two autumn windows errors fell from 0.374 to 0.309 and 0.217 to 0.192°C against holding. The previous daily mean scored 0.351 and 0.235. The direct shear rule scored 0.375 and 0.327.

In 2026 the first six hours raised mean absolute error from 0.093 to 0.100°C. At 20 UTC starts that year, 12-hour root error rose from 0.233 to 0.242°C. Day 14 effectively matched the previous daily mean in both periods.

## Physics

A slower contribution appears useful. The actual active layer, withdrawal and separate velocities remain unmeasured.

## Prediction

A strong temperature candidate over twelve hours falls short for the earliest hours and offers no convincing long-range advantage.

## Decision

Keep the frozen two-path method as a research control. No operational promotion.

## Limitations

At WQ4 and WQ5 on the Feather River request only CDEC temperature sensor 25 and oxygen sensor 61. Frozen transfer on October 23 to December 23, 2024 and 2026, using 44 daily starts per year from October 26 at 08 UTC. Require earlier 48 hourly pairs. Use 336 future hours. The measured clock is a cutoff, with unknown publication and revision times. Exclude 2025. Do not pool the earlier unsupported 2021/23 comparison or use a substitute site.

Only four disjoint starts per autumn and two with eligible day 14 bands. The 2024 and 2026 samples are short historical replays. No independently issued counterpart was identified at the measurement site.

## Reproduction

Follow reproduce.md with the pinned artifacts and native extension. Run python -B verify_final.py public to check the public files and all six CDEC windows plus two CSV response receipts.

## Record history

- 2026-12-29 · Registered the comparison before evaluation.
- 2026-12-29 · Completed the registered checks and saved the comparisons and research decision. No operational change.

[Evidence and original files](https://tripofisch.com/sturgeon/lab-notebook/pool-autumn-temperature-20261229.html#evidence) · [Record](https://tripofisch.com/sturgeon/lab-notebook/records/pool-autumn-temperature-20261229.json)
