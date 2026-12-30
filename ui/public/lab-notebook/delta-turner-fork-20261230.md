# Two routes around Turner Cut's island reduce flow error but worsen timing

[Sturgeon lab notebook](https://tripofisch.com/sturgeon/lab-notebook/delta-turner-fork-20261230.html) · Bay-Delta water pathways · 2026-12-30 · completed

Across seven replays the principal test reduced median discharge error from 43.23 to 41.49 cubic metres per second. It also moved an already early tide about three minutes earlier. A single longer route explained most of the gain.

## Question

Can the island's two paths slow the modeled current enough without damaging nearby flows?

## Method

Trace the shared approach and the two sides of the island using California's 10 m terrain grid at two reference levels. Check the paths against independently mapped banks. Measure three sections per path. Preserve the solver's water volume and surface area once across the three pieces.

Change the resistance and acceleration of one tidal component, with a period of 12 hours and 25 minutes. Calculate the response at fixed endpoint water levels and through a linear network of 553 channels. Repeat with nearby roughness values, an added entrance loss, a different estimate of drag and separately varying water levels at the two openings.

Retain the remainder of the original replay. Compare each test with observed discharge at Turner Cut and the surrounding gauges on the same quarter-hours. Check adjacent water levels and flow reversals. No observation sets the size of the hydraulic change.

## Measured

Use 9,293 measured discharge quarters at Turner Cut from the seven open 2026 replays. Record the median error across periods, the size and timing of the main tidal component and the total number of reversals captured within 90 minutes. The same data appear in multiple tests.

Require improved timing and smaller combined timing and magnitude error in at least five starts at each terrain level. The medians of mean absolute error and root mean square error must improve without losing matched reversals.

## Results

At the lower reference level the two independent paths measure about 884 metres east and 778 metres west after a shared 573 metre approach. Both were supported by mapped water. The primary calculation sends about 36 percent of the oscillating flow east. Actual flow through each opening is unknown.

The measured tidal amplitude was 50.0 cubic metres per second. The original simulation gave 73.2. The two paths reduced this to 66.1. Root mean square error fell from 43.23 to 41.49. Yet the main tide arrived 89 minutes early instead of 86. Timing worsened in all seven periods. Both calculations captured 167 of 338 measured turns.

A longer single path gave almost the same flow error, 41.57 cubic metres per second. Allowing distinct outlet levels moved the timing lead to about 91 minutes. Across all 56 comparisons, no case improved both timing and combined tidal error on even one start. Middle River's root mean square error increased by a median 0.12 cubic metres per second under the main test.

Turner Cut still led the typical timing error at four nearby gauges by 63 to 70 minutes. In this linear network, matching the full discrepancy by changing the local entrance alone would require it to add energy on every date. We never tried such a change.

## Physics

Longer paths explain most of the decrease in flow amplitude. Changing resistance on this reach alone cannot explain the remaining lead with the surrounding hydraulic response fixed.

## Prediction

Lower average flow error came with worse timing on every replay. The registered rule failed at both reference levels.

## Decision

Do not promote the fork or shift an observation clock. Verify the timestamps against an independently timed source, then test the supply of water reaching the upstream split near node 142 and the underestimated Middle River tide.

## Limitations

This linear response study uses existing replays. A new nonlinear run and issued forecast validation would need separate tests. The original drag approximation missed the solver's own water-level difference by a median 50 percent. A second method reduced this to 16 percent. Both moved the current the wrong way.

The map cannot establish which paths carry water throughout the tide. Roughness, bed elevations and local losses remain uncertain. Projecting the western opening onto the shipping channel crosses a 202 metre gap, so its water level is a sensitivity check.

The earlier seasonal discrepancy in the water-level observation clocks remains unresolved. The flow and velocity records may share hardware. The comparison cannot identify faulty hardware or justify a time shift.

## Reproduction

Follow the study guide to reconstruct the seven trusted water caches, route geometry and fixed-frequency calculations. Run the eight mechanical and sampling checks. Both drag estimates, the separate outlet tests, the map and the physical feasibility calculation were reproduced from the archived data.

## Record history

- 2026-12-30 · Registered geometry, control cases and comparison rules before extracting paths or evaluating alternatives. Earlier work found a mapped island and an 86-minute lead.
- 2026-12-30 · Added a measured-section sensitivity and a separate drag estimate after checking geometry and the unperturbed head gradient, before comparing forks.
- 2026-12-30 · The shared-outlet tests advanced the tide. Registered separate outlet pressure and then a post-score physical feasibility calculation. Neither altered the original comparisons.
- 2026-12-30 · Completed all seven dates and retained the original settings. No default or operational change.

[Evidence and original files](https://tripofisch.com/sturgeon/lab-notebook/delta-turner-fork-20261230.html#evidence) · [Record](https://tripofisch.com/sturgeon/lab-notebook/records/delta-turner-fork-20261230.json)
