# When does a passing front make the launch level misleading?

[Sturgeon lab notebook](https://tripofisch.com/sturgeon/lab-notebook/salt-level-transfer-20261230.html) · Whole-system quality assessment · 2026-12-30 · completed

Allowing for a passing front helped Collinsville. Changing the opening level also produced large early errors elsewhere and cost a win against DSM2.

## Question

Can a moving salt front be distinguished from a persistent hydraulic level error without using later measurements?

## Method

Use the six recent 43-site historical simulations and their preceding seven days only. Compare the same corrected hydraulic and station midpoint controls. Across all sites, contrast the mismatch between the previous observed and next modeled 25-hour means with the preceding observed trend and the initial modeled trend. At a moving front those means are separated by one day. A persistent offset and a real passage may be confounded.

First use the minimum same-direction change shared by the last two observed 25-hour means and first two modeled means. Add it to the historical offset only to the extent that it reduces the mismatch toward zero. Second, estimate intrinsic level variability as the median absolute change between successive 25-hour means over the last six days. Remove that much from the magnitude of the correction, never changing sign. Third, as a high-risk alternative treat a transition as two competing water masses. Derive a fractional correction from overlap of observed and simulated interdecile ranges. With high overlap keep the fraction of the offset outside the natural common range, defined as one minus intersection over union. Keep the original offset for disjoint distributions. Apply 120-hour relaxation with no site tuning, require 75 paired quarters and report clipping. No shape adjustment in these variants.

Quantify the five-day and full-period outcome, day one and 14, local losses above 5 percent, omitted starts and stations, and DSM2 QUAL margins on the known 21 and 15 matches. Separate the original three dates from the three transfer dates. Report Collinsville, Jersey Point and Port Chicago. Require both mean errors to improve, four dates to improve at five days and across the full period, no large individual regressions on those horizons and no loss of comparator wins.

## Measured

Station RMSE and MAE in conductivity units, large losses, sign, magnitude and frequency of applied changes.

## Results

Consistent changes before and after launch reduced the opening adjustment at 62 sites and starts. Typical day-to-day variability reduced it at 218, and overlapping salt ranges at 123.

At Collinsville the paired full-period error dropped from 1,146.93 µS/cm to 1,141.71 with the passing front, 1,123.87 with recent variability and 1,110.15 with overlapping ranges. The last approach raised the five-day error at Antioch on October 3 by 44.28 percent.

Across the watershed the paired five-day error fell from 285.24 to 282.88, 279.43 and 280.31 respectively. The approaches had 10, 33 and 23 individual losses exceeding 5 percent. All had full-period regressions over 5 percent too.

The full-period paired regional average improved from 309.76 to 308.70, 307.75 and 307.88. The first preserved 19 of 21 wins against QUAL. The other two each lost a comparison, including one among the five better located stations. Omitting one date reversed the apparent regional benefit of overlap.

## Physics

A front passing a sensor can masquerade as a level error because the two averages cover successive tidal days. Variable levels can also occur when the simulation really has the wrong background concentration.

## Prediction

Regional mean gains masked individual failures on these reused reconstructions. None of the level changes established a better forecast.

## Decision

Reject all three general reductions in the initial adjustment. Keep the unmodified level for the timing experiment and investigate the actual source of the Collinsville difference.

## Limitations

A single station does not distinguish advection from wave asymmetry or local storage. All trials are conditional reconstructions using previously seen dates.

## Reproduction

Use the shared salt transfer guide with pinned local tide inputs. Regenerate the forecast hashes before opening the paired measurements and comparing the saved files.

## Record history

- 2026-12-30 · Recorded controls, acceptance criteria and exclusions before inspecting the new test results.
- 2026-12-30 · Repeated all six predictions and the full matched scoring process. The original controls matched and all 19 shared tests passed.

[Evidence and original files](https://tripofisch.com/sturgeon/lab-notebook/salt-level-transfer-20261230.html#evidence) · [Record](https://tripofisch.com/sturgeon/lab-notebook/records/salt-level-transfer-20261230.json)
