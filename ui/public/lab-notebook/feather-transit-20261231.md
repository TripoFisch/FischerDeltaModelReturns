# Can separate travel times improve the first day above Star Bend?

[Sturgeon lab notebook](https://tripofisch.com/sturgeon/lab-notebook/feather-transit-20261231.html) · Forecast scoring · 2026-12-31 · completed

Waiting for a new upstream wave and adding the nearer Yuba forecast lowered first-day flow error above Star Bend by 34% against holding and 31% against the public forecast on its clock. It won only 11 of 25 starts, so we need an unseen event.

## Question

Does retiring the corrected outlet flow only when new water can arrive protect both first-day and fortnight errors?

## Method

We retained each observed downstream level until new upstream water could arrive. The estimated wave took 58 to 62 hours from Gridley. We began returning to the unadjusted route at 80% of that time and completed it at 125%. Every start used the same original data, geometry and clock estimates as the earlier first-day trial.

One alternative carried only incoming measured changes. A second also allowed issued Yuba flow to enter at its nearer confluence. A third retained only changes whose direction all three clocks agreed on after subtracting the historical size of fluctuations at the gauge.

The first 18 hours of the transit-only trajectory exactly reproduced the previous travelling pulse for all 26 starts. Four synthetic tests covered arrivals from each inlet, speed disagreements, quiet water, missing and future history and a return to the original forecast.

## Measured

Signed, absolute and root mean squared discharge errors in m³/s. Report paired counts, distinct measurements, day-one wins by start, sensitivity to the worst raw residual and matched public forecast times.

## Results

On 25 complete days and 2,400 first-day readings at 2,318 distinct times, holding scored 8.275 m³/s, the raw change forecast 13.982 and the earlier pulse 8.169. Transit alone scored 7.072, adding Yuba guidance 5.452 and requiring agreement 7.210. Mean absolute error with the Yuba fell to 2.24 against 3.25 for holding. On the 600 matching public times it scored 5.532 against the published 8.051.

For the branch estimate, first-half error was 2.567 against holding at 3.957. Second-half error was 7.270 against 11.014. For high readings it was 8.772 against 12.989. Even after improvement, the separate 87 observations from the last partial day gave 56.908 against 61.113. On individual starts, branch RMSE beat holding 11 times and lost 14. Its absolute error improved on only 10 starts.

Across 12 original 14-day runs and 16,077 pairs, branch error was 11.303 against 11.356 for raw change, 13.895 for holding and 15.585 for the one-day join. Days 2 to 7 worsened from 7.241 to 7.336. Days 8 to 14 were identical at 14.438.

## Physics

Upstream water and a nearer tributary have separate wave paths. Applying the shorter delay to already issued Yuba information helped on some large flow changes. The calculation places the Yuba gauge at the confluence and still omits travel down the last part of that tributary.

## Prediction

All three passed the specified pooled tests. The stronger first-day results still depend heavily on larger misses.

## Decision

Keep the public model unchanged. Freeze the branch study separately for the next start. Look for independent transfer to a second confluence.

## Limitations

These development starts overlap both earlier trials and each other. The individual loss count and the incomplete high-flow day limit the case for adoption. There is no direct competing forecast at this exact downstream station.

The station adjustment is a discharge forecast. It does not itself impose a conservative change in the underlying channel storage or allocate water at another junction.

## Reproduction

See README.md for exact frozen input commands, test cases and scoring. Reuse the previous archive and verify the incoming pulse before opening the future measurement window.

## Record history

- 2026-12-31 · Registered the protocol before opening new results.
- 2026-12-31 · Keep the public model unchanged. Freeze the branch study separately for the next start. Look for independent transfer to a second confluence.

[Evidence and original files](https://tripofisch.com/sturgeon/lab-notebook/feather-transit-20261231.html#evidence) · [Record](https://tripofisch.com/sturgeon/lab-notebook/records/feather-transit-20261231.json)
