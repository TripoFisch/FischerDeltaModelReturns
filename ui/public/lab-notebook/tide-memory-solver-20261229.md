# How does the gauge estimate stand beside DSM2 and the local simulation?

[Sturgeon lab notebook](https://tripofisch.com/sturgeon/lab-notebook/tide-memory-solver-20261229.html) · Bay and coastal interfaces · 2026-12-29 · completed

On matching historical clocks, the station estimate was closer than DSM2 QUAL at 9 of 14 starts. It lost on average at the five better-aligned gauges.

## Question

Where there are genuinely matching 2026 observations, how far apart are the two station forecasts, holding, the hydraulic calculation and QUAL?

## Method

Use the fixed six 2026 dates. Compare to historical solver and QUAL summaries only when site, launch, target period, count and the previous common measurement identity agree. Compare the same baseline and archived held reading before accepting any old benchmark. Include separate figures for the seven shared gauges and the five stricter locations. Never infer QUAL skill on a missing site or date. Retain the different support of an hourly station sensitivity and an earlier dense method.

Preserve an independent alternate reporting test with at least 126 occupied hours per week, nonconstant input, an observation within three hours, 20 of 25 hours covered, both closing edges represented and no internal gap over three hours. Permit twenty finite paired closing slots with the same closing-hour test. Use the common 24-observation diagnostic from prior solver studies and the stricter 80% mask separately. Never alter measured target clocks or fill gaps. State when fewer than fourteen full days were available.

Check the earlier week-only direct tide as a fallback when an older week is missing. Report qualified and missed starts, errors and changes in both directions, and the challenge of outperforming a held reading at the same station. Exclude transfer periods with no matching QUAL clock. Keep the earlier phase and support caveats.

## Measured

Require measured agreement with prior solver scores and no inclusion of an ineligible comparison. Report conditional comparisons separately. No external forecast win can be inferred from a hindcast.

Each case is one station at one launch. Evaluate mean of case RMS errors in µS/cm, the number of smaller errors and losses over 5%, with matched holding. Disaggregate by calendar and retain unsupported comparisons. No selection or retuning from the transfer outcomes. No change to the published product.

## Results

All 917 available earlier solver rows matched the station names, clocks, accepted counts and baseline errors. Held errors matched where available. The transition and the 80% target rule left two QUAL dates, October 18 and November 2, with seven sites. Mean whole-window RMS in µS/cm was 751.40 for the transition, 798.71 for QUAL, 795.19 for the raw solver, 710.62 for the corrected hydraulic control and 1,327.00 for holding.

The five better-aligned positions gave 696.12 for the transition and 528.74 for QUAL over ten comparisons. The transition won five. A direct weekly fallback adds October 3 to the seven-site overlap. Then station RMS was 749.46 against 859.41 for QUAL, with 14 wins over 21 starts.

Among all six 2026 launches, relaxing the input rule while keeping 80% measured targets changed two-week support from 132 to 133 starts. Requiring only 24 readings instead gave 134 and 146, covering more sparse records at the cost of weaker verification.

On November 19 the Port Chicago archive had 796 of 1,328 readings. That failed the full-window coverage requirement. Its first five days qualified with 463 readings. There is no matched QUAL comparison at that start.

## Physics

These are electrical measurements at specific locations. Two disputed positions, Prisoners Point and Port Chicago, account for much of the difference between the seven-site and five-site results.

## Prediction

There is no like-for-like issued contest. The models use reconstructed forcing while the station estimator can use that site's previous readings.

## Decision

Keep the seven- and five-site comparisons separate. Do not convert these historical errors to a public forecast ranking.

## Limitations

QUAL and the solver use their own hydraulic inputs. The station estimates can use local earlier readings. This is a matched-error diagnostic with unequal information and no issued forecast contest.

Use revision 51a9632a2dc45e39ad95508689fe977878f4652a. Use previously open CDEC sensor 100 station snapshots for the April 1 and September 1 launches in 2017 and 2018 as development cases. Hold the method fixed for the April 1, 2022, April 1, 2023 and September 1, 2023 CDEC launches. Earlier studies used those dates for other forecasts. The six previously examined 2026 cases are August 19, September 3, October 3, October 18, November 2 and November 19. No late spring or September 2022 cases, USGS archives, profiles, other gate or salt trials, 2025 data or new network requests. Run offline. Preserve all archives.

## Reproduction

Run quickcheck.py for the compact numerical audit, then use the linked replay guide for the complete computation. The input index records public sources and quality constraints. The guide distinguishes the commands that use public evidence alone.

## Record history

- 2026-12-29 · Registered the comparison, cases, eligibility and acceptance tests before evaluation.
- 2026-12-29 · Keep the seven- and five-site comparisons separate. Do not convert these historical errors to a public forecast ranking.

[Evidence and original files](https://tripofisch.com/sturgeon/lab-notebook/tide-memory-solver-20261229.html#evidence) · [Record](https://tripofisch.com/sturgeon/lab-notebook/records/tide-memory-solver-20261229.json)
