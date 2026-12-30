# Is the remaining salt error a displaced front or the wrong background?

[Sturgeon lab notebook](https://tripofisch.com/sturgeon/lab-notebook/salt-front-diagnosis-20261230.html) · Whole-system quality assessment · 2026-12-30 · completed

The biggest salt misses survived checks for isolated readings. Collinsville needs a better estimate of background salt. At Emmaton the timing of the tide deserves a separate test.

## Question

What part of the apparent failure at Collinsville and Rio Vista survives meter sensitivity, shifting tide phase or separating the slowly varying background?

## Method

Diagnose the six original recent histories and already opened quarter-hour verification records only. No fitting or forecast adjustment. Reproduce existing matched controls against raw hydraulic, corrected hydraulic, station estimate, ordinary and continuous midpoints, and holding. Give the location of remaining losses at the 21 QUAL matches over five days and both weeks and keep the two less certain positions separate.

For every eligible station and period, decompose squared error into the exact sum of errors in 25-hour block means and centered deviations, using paired valid slots and keeping partial final blocks. At least 80% support for the main comparison. Compare raw, uniform and combined errors on the same measurements. For full blocks independently compute a best possible timing adjustment over plus or minus two hours in 15-minute steps on a common interior and compare the remaining centered errors. Keep this diagnostic strictly separate from any forecast claim.

Audit station-specific minimum and maximum values, gaps, the largest single error, isolated one-quarter peaks and sensitivity to dropping each most influential 25-hour block. Show both weighted and equal-site results where relevant. Focus on Collinsville, Rio Vista, Jersey Point, Antioch, Sherman Island, Emmaton, Port Chicago, and the scale of errors in other reaches. Check the station evidence against mapped and measured site and channel positions available in the checkout. Do not relocate a station or discard a measurement from an error alone.

## Measured

Squared-error attribution by station, timing ceiling, magnitude of sensitivity to isolated readings and blocks, matched competitor margins and mapped support.

## Results

Across 213 station starts the combined reconstruction missed measurements by 309.12 µS/cm on average, compared with 414.56 for unadjusted hydraulics and 576.92 for holding. The five-day results across 210 starts were 283.20, 399.90 and 538.86. These are means of station root mean square errors. The last replay covers 332 of 336 hours.

Differences in 25-hour means account for 64.1% of total squared error across both weeks. The median share per record is 74.2%. Removing 319 isolated excursions for sensitivity only changes the average from 309.12 to 309.07. Removing the single worst observation per record gives 308.17. Even omitting each most influential 25-hour block leaves 292.86.

At Collinsville the means explain 61.9% of squared error, compared with 24.8% at Rio Vista. No isolated return was flagged at Collinsville. Its October 18 mean bias was -1,307 µS/cm and November 2 bias was +924. In October raw hydraulics scored 1,137, DSM2 QUAL 1,142 and the combination 1,682. On November 2 the errors were 1,266, 1,261 and 1,352. A fixed offset risks increasing one of those misses.

Choosing the best timing separately for each tide block after seeing the measurements could remove 19.3% of the centered squared error on the shared interior, including 69.0% at Emmaton and 45.3% at Antioch. This uses hindsight.

The combination beat QUAL at 17 of 21 matches over five days and 19 of 21 overall. Five-day losses were at Collinsville and Jersey Point on October 18 and November 2. Both longer losses were at Collinsville. Excluding Port Chicago and Prisoners Point leaves 11 of 15 and 13 of 15 wins and mean errors of 444 versus 607 and 487 versus 616 µS/cm respectively.

All 43 model samples reproduced from the axes. The selected metadata or map anchors match 26 exact codes. Collinsville lies 583 m off the axis but only 23 m along the channel from the sample. Port Chicago differs by about 2.15 km along it. The Prisoners Point map anchor is closer to channel 42 than 41. The selected sources have no same-code location for Jersey Point or Sherman Island.

## Physics

A bank sensor and a channel average can see different water. The two Collinsville errors point in opposite directions and persist across many tides. These checks do not identify a faulty sensor or prove why the water differs.

## Prediction

This is a breakdown of historical reconstructions with reused measurements and reconstructed forcing. Neither the shifted waves nor the omissions are forecasts.

## Decision

Keep the original measurements and locations. Investigate why the correction persists when the modeled salt supply changes. Test wave timing independently using only earlier tides. No operational change.

## Limitations

The optimal time shift and omitted observations use observed outcomes. They are diagnostic only. No new sealed dates, hydraulic forcing or measurement downloads.

## Reproduction

Use the included guide and archived phase predictions. Five synthetic tests passed. Two runs from the same inputs produced identical tables and all controls reproduced.

## Record history

- 2026-12-30 · Recorded controls, acceptance criteria and exclusions before inspecting the new test results.
- 2026-12-30 · Checked positions separately and kept uncertain sites visible in their own comparison.

[Evidence and original files](https://tripofisch.com/sturgeon/lab-notebook/salt-front-diagnosis-20261230.html#evidence) · [Record](https://tripofisch.com/sturgeon/lab-notebook/records/salt-front-diagnosis-20261230.json)
