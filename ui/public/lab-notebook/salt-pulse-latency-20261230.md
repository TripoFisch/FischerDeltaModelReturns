# Can a clock inferred from past tides withstand gaps in the latest observations?

[Sturgeon lab notebook](https://tripofisch.com/sturgeon/lab-notebook/salt-pulse-latency-20261230.html) · Whole-system quality assessment · 2026-12-30 · completed

Averaging two estimates of tide timing helped even after withholding the last six hours of readings. The improvement was smaller with stale data and a first-day problem remained at Mallard.

## Question

Do wave and rate shifts help when both the station estimate and hydraulic adjustment lose the last hour or six hours, or the last reading is distorted?

## Method

Keep the four phase delivery inputs for all six recent starts. Verify past-only masks, original time axis, issue and cutoff, the earlier continuous controls and all nominal clock predictions exactly. Apply the same three signed shifts determined separately under each mask. Compare a fourth approach requiring wave and rate agreement, with the smaller supported shift. Two other alternatives are an equal midpoint of the two shifted anomalies and a confidence adjustment applying the smaller shift scaled by one minus their absolute shift difference divided by eight, with no adjustment on disagreement of direction.

Use independent graded predictions after freezing twice. Compare each with its own continuous control on identical readings. Keep 80% dense coverage and the original QUAL comparison. Show one day, five days, both weeks, day 14, station counts, raw losses over 5 percent, wins against holding and comparator, case changes, Emmaton, Mallard, Jersey Point, Collinsville and Rio Vista. Include the intersection of the four modes, gaps in coverage and both competitor masks. Repeat omission of each site and each date.

Require lower paired RMSE and MAE on at least four dates at both main horizons with a better overall mean for both errors. No large losses or lost individual wins against QUAL or holding. Highlight extremes on individual days. Treat all six historical dates as previously seen. Do not promote to issued predictions.

## Measured

Error, uncertainty over delivery scenarios, lag choices, temporal and geographic sensitivity.

## Results

With nominal inputs the midpoint of the wave and rate alternatives lowered the five-day mean RMSE from 283.20 to 279.21 µS/cm and the mean absolute error from 234.99 to 232.00. Full replay errors fell from 309.12 to 307.16 and 254.60 to 253.09 respectively.

A one-hour delay still gave 286.12 to 282.11 over five days and 310.09 to 308.12 overall. Artificially inflating the latest reading by 30% gave 299.07 to 295.03 over five days and 316.11 to 314.13 overall. The gain is small compared with the harm from a faulty reading.

The six-hour delay left 208 five-day and 211 full-window station records. RMSE fell from 279.32 to 276.69 and 307.98 to 306.73. On those same records with immediate delivery the changes were 278.36 to 274.29 and 304.99 to 302.99. Emmaton five-day error after adjustment ranged from 456 to 503 across the scenarios.

The midpoint improved both errors on at least five dates in each main comparison. It lost no prior win over holding or QUAL and no start deteriorated more than 5% on those horizons. The crossing-only test had one such five-day loss with six hours missing. The midpoint still had a first-day loss above 5% at Mallard in three of four scenarios.

On 21 matched QUAL comparisons the midpoint won 17 five-day and 19 complete comparisons without delays, 16 and 17 after one hour, 17 and 17 after six hours, and 16 and 17 under the faulty-reading scenario.

## Physics

The time of a salt pulse carries information beyond the last measured concentration. Requiring repeated earlier tides can tolerate a short gap, while losing much of the last rising or falling limb reduces the evidence.

## Prediction

The midpoint met the main historical checks. Even with the correction, stale or inaccurate measurements can worsen absolute error. The four scenarios are related stress tests of the same dates.

## Decision

Retain the midpoint and rate estimates for independent testing. Reject the crossing-only approach as a robust fallback. Check the first-day error and estimate the duration of any timing benefit independently before adopting a forecast change.

## Limitations

The four masks share outcomes. They cannot establish true receipt times or forecast forcing.

## Reproduction

Run the two-stage guide using the prior locked stress and timing inputs. All 28 combined checks passed. Two runs reproduced 24 forecast sets and all comparison files.

## Record history

- 2026-12-30 · Recorded controls, acceptance criteria and exclusions before inspecting the new test results.
- 2026-12-30 · Checked the nominal predictions against the earlier three-wave trial, then scored on the prior delivery masks and their intersection.

[Evidence and original files](https://tripofisch.com/sturgeon/lab-notebook/salt-pulse-latency-20261230.html#evidence) · [Record](https://tripofisch.com/sturgeon/lab-notebook/records/salt-pulse-latency-20261230.json)
