# Does supplying the recorded river and sea inputs through the previous interval improve the transferred state?

[Sturgeon lab notebook](https://tripofisch.com/sturgeon/lab-notebook/delta-franks-inputs-20261230.html) · Bay-Delta water pathways · 2026-12-30 · completed

Refreshing earlier river and sea measurements improved the overall error slightly. At Holland, changing the starting concentration had a much larger effect than updating the inflows alone.

## Question

Can changing the donor sediment inputs after their prior issue from an assumed constant to archived readings correct the warmup bias?

## Method

Reconstruct sediment forcing for both earlier intervals using the verified archive and only the configured boundary series up to the transfer. Never fill a missing boundary from a checking station. Retain the default physical conversion and explicitly count gaps, holds and checks.

Compare the full predecessor and matched 149-hour predecessor with updated source values against their own baseline on the two supported November dates. Incomplete support remains diagnostic. No tuning.

In the shorter test, refreshing the boundary values at the start changes the uniform seed too. Repeat the refreshed short interval with the same initial concentration as the unrefreshed short interval to separate these effects.

## Measured

Use all eligible quarter-hour proxy observations at the five sites on November 2 and November 19. Reproduce paired pressure and direction checks and use the existing error guards. Compare to earlier models and keeping the last Holland reading.

Require lower absolute, root mean square and centered squared errors at Holland on each date. Require both five-site averages to fall for each week and overall, and both averages to fall at the other four sites combined. Veto any station-period loss above one percent.

## Results

Recorded or interpolated measurements supported all 1,728 river time slots at each inlet. Both Benicia sensors supported 529 of 768 time slots in the first window and all 960 in the second. The other 239 retained the earlier held value.

Changing the full earlier inputs reduced five-site root mean square error from 6.215 to 6.198 estimated mg/L. Holland changed from 1.0207 to 1.0212 and mean absolute error at MAL rose 2.14 percent on November 2.

In the 149-hour comparison Holland error was 1.2453 with held inputs, 1.4074 after updating the incoming series and starting concentration, and 1.2444 with updated inputs and the original start. The lowest five-site error was 6.141 but the November 2 absolute error at Rio Vista was still 65.2 percent above the paired control.

## Physics

Using both sensors reduced the sea concentration jumps from 16.81 and 10.88 mg/L to 0.72 and 0.43. The earlier archive contains revisions and the missing sea observations constrain interpretation.

## Prediction

The starting concentration accounts for most of the short-interval difference at Holland. The November 2 Rio Vista average remained 2.78 mg/L against an optical estimate of 8.03 after renewing the full trajectory.

## Decision

Retain the current initialization. Check the measured supply, transfer, sensor depths and turbidity conversion between Freeport and Rio Vista before changing model physics.

## Limitations

The frozen inputs include revisions. Source turbidity conversions and the water trajectories remain uncertain. Reconstructed histories are not archived operational forecasts.

## Reproduction

Use the matching derived archives and instructions in this study.

## Record history

- 2026-12-30 · The preceding input archives use held values after their own issue. Registered a separate recorded-input test before reading the new boundary support or scoring any amended run.
- 2026-12-30 · Registered the fixed-seed control before evaluating the refreshed trajectories. The seed is drawn from the unmodified earlier run, never from the verification samples.
- 2026-12-30 · Completed six measured-input replays including the fixed-seed controls, counted remaining gaps and retained failures against the earlier runs and paired benchmark.

[Evidence and original files](https://tripofisch.com/sturgeon/lab-notebook/delta-franks-inputs-20261230.html#evidence) · [Record](https://tripofisch.com/sturgeon/lab-notebook/records/delta-franks-inputs-20261230.json)
