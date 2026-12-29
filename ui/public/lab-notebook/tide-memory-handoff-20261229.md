# Can the weekly tide carry days six to fourteen after the starting bias fades?

[Sturgeon lab notebook](https://tripofisch.com/sturgeon/lab-notebook/tide-memory-handoff-20261229.html) · Bay and coastal interfaces · 2026-12-29 · completed

Keeping the starting correction for five days and then returning gradually to the weekly tide reduced later-period errors in both open transfer groups. Earlier development dates and Port Chicago were exceptions.

## Question

The recent correction helped most near launch. The direct weekly tide led later. Can we move between them without adding a jump at the end of day five?

## Method

This follow-up uses the opened scores and has no untouched test group. Preserve the earlier station forecast through hour 120. Between hours 120 and 145, shift to the direct weekly tide with a half cosine of length 25 hours, preserving value and slope at the endpoints. Compare a hard switch, a longer 120-hour smooth shift, using both throughout at equal weights, reversing the order and a direct-only control. Revert to the direct tide when historical support for both is unavailable.

Freeze station-only arrays separately before adding the conditional half-and-half hydraulic calculation in the six recent cases. Keep the hydraulic method constant, allowing only the station contribution to change. Measure first five days, days 6–14, week two, last day and full-period RMS, per-start wins and adverse cases, comparison with holding and historical QUAL where supported. Include three calendar groups, Port Chicago, and date or station omissions.

Measure the extra change produced by changing weights alone between time steps. Compare its peak magnitude for abrupt and smooth transitions, checked against the expected maximum change in the half-cosine weight. Do not interpret the switching artifact as observed water motion.

## Measured

A candidate must retain first-five-day performance exactly, avoid a discontinuity and beat both fixed methods at full horizon on calendar and recent dates. Preserve the earlier mixture as a control. No selection for production from a follow-up motivated by the same outcomes.

Each case is one station at one launch. Evaluate mean of case RMS errors in µS/cm, the number of smaller errors and losses over 5%, with matched holding. Disaggregate by calendar and retain unsupported comparisons. No selection or retuning from the transfer outcomes. No change to the published product.

## Results

Starting after hour 120, a 25-hour cosine transition preserved every first-five-day estimate. Full-period mean RMS fell from 306.93 to 284.68 µS/cm on 107 calendar test starts, and from 407.60 to 402.88 on 213 recent starts. Using the direct weekly tide throughout gave 287.28 and 408.55. The regional advantage over both survived omitting any individual station or date.

The same transition hurt development cases, 206.95 rather than 196.45, and Port Chicago in 2026, 2,195.94 rather than 2,173.24. The largest single change due to changing weights was 110.76, compared with 2,831.06 for an abrupt switch. A slower 120-hour transition limited the largest step to 23.23.

In the separate conditional mixture with hydraulic reconstruction the 25-hour change gave 311.02 over 213 starts. Fixed station alternatives gave 315.75 and 313.00. The slower change gave 310.26. On 21 shared comparisons the 25-hour estimate gave 585.76 against 859.41 for DSM2 QUAL, winning 18. The first-five-day comparison was unchanged at 537.80 against 860.91 with 17 wins.

## Physics

A smooth handoff reduces artificial jumps between two point predictions. The velocity, salt flux and total salt of the regional simulation do not change.

## Prediction

This follow-up was suggested by these very outcomes. The new rule needs fresh starts and an operational forcing archive before any independent skill claim.

## Decision

Freeze the 25-hour transition and slower control for new calendar and forcing tests. Do not promote either now.

## Limitations

The overlap of results that suggested this question and those used to answer it precludes an independent accuracy claim. The hydraulic half remains a conditional replay.

Use revision 51a9632a2dc45e39ad95508689fe977878f4652a. Use previously open CDEC sensor 100 station snapshots for the April 1 and September 1 launches in 2017 and 2018 as development cases. Hold the method fixed for the April 1, 2022, April 1, 2023 and September 1, 2023 CDEC launches. Earlier studies used those dates for other forecasts. The six previously examined 2026 cases are August 19, September 3, October 3, October 18, November 2 and November 19. No late spring or September 2022 cases, USGS archives, profiles, other gate or salt trials, 2025 data or new network requests. Run offline. Preserve all archives.

## Reproduction

Run quickcheck.py for the compact numerical audit, then use the linked replay guide for the complete computation. The input index records public sources and quality constraints. The guide distinguishes the commands that use public evidence alone.

## Record history

- 2026-12-29 · Registered the comparison, cases, eligibility and acceptance tests before evaluation.
- 2026-12-29 · Freeze the 25-hour transition and slower control for new calendar and forcing tests. Do not promote either now.

[Evidence and original files](https://tripofisch.com/sturgeon/lab-notebook/tide-memory-handoff-20261229.html#evidence) · [Record](https://tripofisch.com/sturgeon/lab-notebook/records/tide-memory-handoff-20261229.json)
