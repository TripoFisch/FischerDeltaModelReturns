# How much of the apparent salt gain depends on a particular day or a gauge error?

[Sturgeon lab notebook](https://tripofisch.com/sturgeon/lab-notebook/delta-drift-margin-20261231.html) · Forecast verification · 2026-12-31 · completed

Across the historical fortnight, the experimental salt estimate won at all 23 conductivity gauges against DSM2. Eighteen wins survived the full stress test. A shared three-day period was important at three upstream gauges.

## Question

Would the lasting salt correction still win if a faulty reading, a storm or a single launch mattered less?

## Method

Use the unchanged forecast file from delta-drift-context-20261231 and the same December 31 00 UTC verification archive. Require all 350 original station and lead-day comparisons. Keep the full conductivity denominator, including published Sturgeon wherever the experimental estimate was unavailable. Compare against DSM2 and issued Sturgeon separately. Include holding only on the common subset with a usable pre-issue reading. Keep days 1 and 14, all fourteen days, the later three-day starts and the latest one-day starts separate.

For each gauge measure the change in mean squared error, giving equal weight first to forecast pairs and then to distinct recorded times. Test the lowest remaining advantage after leaving out each single observation and its repetitions, each UTC publication date, each observation date, and each three-calendar-day observation block in turn. Report when omission leaves no data. Also require a majority of individual publication dates to favor the candidate. No row is deleted from the original score.

Calculate the signed constant correction in conductivity that would produce an exact tie. Also find the smallest worst-case absolute and proportional bounds on a common reading error that can overturn a result. All forecasts using the same timestamp see exactly the same perturbed observation. Sum their signed differences before taking absolute values. Stress arbitrary reading changes bounded by 1, 2 and 5 percent of the measured value. These examples are hypothetical, without assigning a tolerance to any instrument. Check that the analytic change agrees with explicit perturbations.

Call a station win stable for this study only when it wins on both weighting schemes, on a majority of launch dates, after each omission with sufficient data, and against arbitrary two percent common reading changes. Report incomplete omissions separately and do not award stability when an entire sample can disappear. Examine the closest margins and check whether the majority survives for both reference forecasts and holding. The historical windows were already used for development. This cannot validate the new method on fresh data.

## Measured

Conductivity error in µS/cm, distinct recorded times, publication dates, largest influence of omitted blocks and hypothetical measurement error needed for a tie.

## Results

Reproduced all 56,418 original salt and conductivity comparisons. The 51,890 conductivity pairs used 12,009 distinct readings. Every full-window win against DSM2 survived giving each reading equal weight and dropping any one reading with all its repetitions.

Omitting December 15–17 reversed the advantage at Freeport, Georgiana Slough and the Sacramento River above the Delta Cross Channel. At Middle River, adding 1.19 µS/cm to all measurements would tie the result. These are sensitivity calculations, not findings of gauge failure.

Across all days the combined stress test retained 18 wins against DSM2, 17 against issued Sturgeon and 16 against holding the last reading. On day 14 the corresponding counts were 16, 14 and 13. Holding was compared only where a prior reading was available.

The later three-day panel retained 15 wins against DSM2. In the latest one-day panel all observations fit inside one three-day gap. That test cannot establish stability. Three synthetic tests and direct changes to repeated observations at 1, 2 and 5 percent passed.

## Physics

Several connected stations can respond to a single freshwater pulse. A shared interval that changes several results merits a test of source timing before attributing the discrepancy to individual instruments.

## Prediction

A majority of the full-window victories withstand record weighting, omissions and common errors bounded by two percent of each reading. Five of the 23 apparent wins against DSM2 fail at least one check.

## Decision

Retain the estimate as a prospective candidate. Check the upstream pulse in mid-December and the less successful later starts. No instrument adjustment or operational change is supported.

## Limitations

Overlapping forecasts and the same storm do not supply independent trials. No sensor uncertainty, meteorology or model input is inferred from these stresses.

Only a new prospective run can test whether the correction transfers. Any analysis of a particular date is exploratory.

## Reproduction

Use the December 31 00 UTC scoring snapshot and sealed forecast from delta-drift-context-20261231. Follow README.md to generate the station and network tables.

## Record history

- 2026-12-31 · Recorded the comparison, prior inputs and decision criteria before evaluating outcomes.
- 2026-12-31 · Retain the estimate as a prospective candidate. Check the upstream pulse in mid-December and the less successful later starts. No instrument adjustment or operational change is supported.

[Evidence and original files](https://tripofisch.com/sturgeon/lab-notebook/delta-drift-margin-20261231.html#evidence) · [Record](https://tripofisch.com/sturgeon/lab-notebook/records/delta-drift-margin-20261231.json)
