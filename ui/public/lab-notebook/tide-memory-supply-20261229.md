# Can a hydraulic estimate supply the slow salt change missing from a local tide?

[Sturgeon lab notebook](https://tripofisch.com/sturgeon/lab-notebook/tide-memory-supply-20261229.html) · Bay and coastal interfaces · 2026-12-29 · completed

The two imperfect estimates supplied different information. In a historical reconstruction, their simple average beat replacing the entire slowly varying salt level.

## Question

How far can a station calculation go if the slower change must come from a physically connected network?

## Method

Compare only the six open 2026 periods as a separate conditional diagnosis. Read the earlier solver field with its verified digest and designated forecast hours only. Use histories and frozen estimates from the gauge study without allowing any observations from later times. Recover the prior five-day hydraulic fading adjustment with its archived code or matched controls. Preserve the condition that this field is a historical reconstruction and can include forcing beyond launch.

Average each hydraulic trajectory, its fading correction and the gauge estimate over a moving 25 hours. At endpoints use a full 25-hour window shifted back inside support. Add the change in the solver's mean since the first window to the gauge trajectory. Compare doing so half way and in the opposite direction. Alternatively, replace the slow level by the fading hydraulic estimate altogether while preserving the station's variations on shorter scales. Reverse that assignment and also compare an equal-weight average and a median with the raw hydraulic field as the third member.

Use the five-day station blend when available and the weekly local tide otherwise. Test both strict and expanded eligibility, days 1–5, full period, week two and last day, whole network and matched QUAL stations. Do not infer improvement where the gauge is unavailable. Compare to earlier fade, raw and holding for the same sites. Record clipping and large adverse cases.

## Measured

Seek a lower average than the earlier fading control, the gauge prediction and raw solver on both horizons and majorities of sites. Keep the recovery, coverage and delayed-start limitations visible.

Each case is one station at one launch. Evaluate mean of case RMS errors in µS/cm, the number of smaller errors and losses over 5%, with matched holding. Disaggregate by calendar and retain unsupported comparisons. No selection or retuning from the transfer outcomes. No change to the published product.

## Results

On 213 starts with at least 80% of the verifying measurements, mean full-period RMS was 414.56 µS/cm for the hydraulic reconstruction, 370.85 with its usual starting adjustment and 407.60 for the local estimate including its short-history fallback. Their equal average after adjustment gave 315.75. This beat the adjusted hydraulic estimate on 151 starts and lost by over 5% on 51.

Transferring the modeled change in 25-hour mean gave 364.15, halving it gave 363.90 and reversing it gave 572.29. Taking only the corrected modeled level gave 357.01. Taking only the modeled tide gave 420.18. The three-member median gave 366.42.

At Port Chicago, adding the modeled change gave 1,743.85 on the five qualifying full periods. The equal average gave 1,888.77 and the corrected hydraulic estimate 2,052.08. For the first five days at all six starts the average lost narrowly to that hydraulic control, 1,846.88 against 1,804.13.

The equal average reduced error by 791.02 at Antioch on September 3 but raised it by 546.41 at Port Chicago on August 19. Negative-value clipping was required in the reverse and modeled-tide arms at 4,958 and 4,241 predicted intervals. The mean required none.

## Physics

The two trajectories differ in their slowly varying salt level and tidal variation. Solely retaining the hydraulic mean or tide did not capture the benefit.

## Prediction

This procedure combines station predictions with reconstructed forcing. It establishes a conditional signal worth comparing to the earlier midpoint.

## Decision

Advance to the control experiment. Do not overwrite salt mass, the released solver or operational outputs.

## Limitations

The earlier hydraulic reconstruction is conditional. A low error would identify a mechanism to test on genuinely issued forcing and would not be an operational result. No replacement of simulated salt mass occurs.

Use revision 51a9632a2dc45e39ad95508689fe977878f4652a. Use previously open CDEC sensor 100 station snapshots for the April 1 and September 1 launches in 2017 and 2018 as development cases. Hold the method fixed for the April 1, 2022, April 1, 2023 and September 1, 2023 CDEC launches. Earlier studies used those dates for other forecasts. The six previously examined 2026 cases are August 19, September 3, October 3, October 18, November 2 and November 19. No late spring or September 2022 cases, USGS archives, profiles, other gate or salt trials, 2025 data or new network requests. Run offline. Preserve all archives.

## Reproduction

Run quickcheck.py for the compact numerical audit, then use the linked replay guide for the complete computation. The input index records public sources and quality constraints. The guide distinguishes the commands that use public evidence alone.

## Record history

- 2026-12-29 · Registered the comparison, cases, eligibility and acceptance tests before evaluation.
- 2026-12-29 · Advance to the control experiment. Do not overwrite salt mass, the released solver or operational outputs.

[Evidence and original files](https://tripofisch.com/sturgeon/lab-notebook/tide-memory-supply-20261229.html#evidence) · [Record](https://tripofisch.com/sturgeon/lab-notebook/records/tide-memory-supply-20261229.json)
