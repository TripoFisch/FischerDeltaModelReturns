# Can the weekly tide carry days six to fourteen after the starting bias fades?

The recent correction helped most near launch. The direct weekly tide led later. Can we move between them without adding a jump at the end of day five?

## Procedure

This follow-up uses the opened scores and has no untouched test group. Preserve the earlier station forecast through hour 120. Between hours 120 and 145, shift to the direct weekly tide with a half cosine of length 25 hours, preserving value and slope at the endpoints. Compare a hard switch, a longer 120-hour smooth shift, using both throughout at equal weights, reversing the order and a direct-only control. Revert to the direct tide when historical support for both is unavailable.

Freeze station-only arrays separately before adding the conditional half-and-half hydraulic calculation in the six recent cases. Keep the hydraulic method constant, allowing only the station contribution to change. Measure first five days, days 6–14, week two, last day and full-period RMS, per-start wins and adverse cases, comparison with holding and historical QUAL where supported. Include three calendar groups, Port Chicago, and date or station omissions.

Measure the extra change produced by changing weights alone between time steps. Compare its peak magnitude for abrupt and smooth transitions, checked against the expected maximum change in the half-cosine weight. Do not interpret the switching artifact as observed water motion.

## Evidence and decision

A candidate must retain first-five-day performance exactly, avoid a discontinuity and beat both fixed methods at full horizon on calendar and recent dates. Preserve the earlier mixture as a control. No selection for production from a follow-up motivated by the same outcomes.

Each case is one station at one launch. Evaluate mean of case RMS errors in µS/cm, the number of smaller errors and losses over 5%, with matched holding. Disaggregate by calendar and retain unsupported comparisons. No selection or retuning from the transfer outcomes. No change to the published product.

## Limits and scope

The overlap of results that suggested this question and those used to answer it precludes an independent accuracy claim. The hydraulic half remains a conditional replay.

Use revision 51a9632a2dc45e39ad95508689fe977878f4652a. Use previously open CDEC sensor 100 station snapshots for the April 1 and September 1 launches in 2017 and 2018 as development cases. Hold the method fixed for the April 1, 2022, April 1, 2023 and September 1, 2023 CDEC launches. Earlier studies used those dates for other forecasts. The six previously examined 2026 cases are August 19, September 3, October 3, October 18, November 2 and November 19. No late spring or September 2022 cases, USGS archives, profiles, other gate or salt trials, 2025 data or new network requests. Run offline. Preserve all archives.
