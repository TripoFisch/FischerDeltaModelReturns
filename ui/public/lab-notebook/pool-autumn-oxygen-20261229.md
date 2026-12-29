# Do incoming oxygen changes retain skill in autumn?

[Sturgeon lab notebook](https://tripofisch.com/sturgeon/lab-notebook/pool-autumn-oxygen-20261229.html) · Cool-season water quality · 2026-12-29 · completed

A method that helped late-summer oxygen now lost to holding in both cooler periods.

## Question

Can a day-to-day oxygen change at the upstream bend improve temperature-paired and raw oxygen estimates at the gate?

## Method

Use the previously frozen arriving oxygen innovation. Compare against the original controls on fully paired temperatures, paired histories with unpaired oxygen targets, and raw oxygen histories and targets. Preserve drift, alternate launch time, and negative concentration counts.

## Measured

Freeze the two-path temperature and upstream oxygen pulse from the earlier study. At each site and period evaluate against holding, repeating the previous daily mean and repeating the cycle. Require lower RMSE and MAE than each at hours 1–6 and 7–12 for both years, including a withheld hour and the alternate clock. For an operational result also require lower daily and day-14 error, full support, enough positive and negative events and no extra missed or false calls. Missing data and failures must remain visible. Exploratory alternatives do not replace failed tests.

## Results

Over twelve hours, the oxygen change method scored 0.209 mg/L against 0.178 holding in 2024 and 0.208 against 0.146 in 2026. The previous daily mean scored 0.158 and 0.156.

No raw oxygen hours were lost by requiring temperature at the same time. There were no simultaneous instrument zeros or negative primary forecasts. The inversion of the earlier advantage cannot be blamed on that October 2026 issue.

## Physics

An additive upstream change on top of the daily cycle can overstate the incoming pulse in other operating conditions.

## Prediction

The response does not transfer safely between seasons. The strongest loss was in the first six hours.

## Decision

Reject a fixed daily oxygen pulse as a general rule and examine how to distinguish different release and mixing regimes.

## Limitations

At WQ4 and WQ5 on the Feather River request only CDEC temperature sensor 25 and oxygen sensor 61. Frozen transfer on October 23 to December 23, 2024 and 2026, using 44 daily starts per year from October 26 at 08 UTC. Require earlier 48 hourly pairs. Use 336 future hours. The measured clock is a cutoff, with unknown publication and revision times. Exclude 2025. Do not pool the earlier unsupported 2021/23 comparison or use a substitute site.

Only four disjoint starts per autumn and two with eligible day 14 bands. The 2024 and 2026 samples are short historical replays. No independently issued counterpart was identified at the measurement site.

## Reproduction

Follow reproduce.md with the pinned artifacts and native extension. Run python -B verify_final.py public to check the public files and all six CDEC windows plus two CSV response receipts.

## Record history

- 2026-12-29 · Registered the comparison before evaluation.
- 2026-12-29 · Completed the registered checks and saved the comparisons and research decision. No operational change.

[Evidence and original files](https://tripofisch.com/sturgeon/lab-notebook/pool-autumn-oxygen-20261229.html#evidence) · [Record](https://tripofisch.com/sturgeon/lab-notebook/records/pool-autumn-oxygen-20261229.json)
