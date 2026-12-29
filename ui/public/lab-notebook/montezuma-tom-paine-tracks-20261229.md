# Do whole sounding tracks recover the missing sections?

[Sturgeon lab notebook](https://tripofisch.com/sturgeon/lab-notebook/montezuma-tom-paine-tracks-20261229.html) · Suisun Marsh · 2026-12-29 · completed

Twenty-two connected sounding tracks resolve more of the channel. Thirteen support a substantial shortfall of surveyed area relative to the archive at 2 ft. One provides a direct comparison at 3 ft under every check.

## Question

Can complete, physically connected survey lines remove strip-edge and chainage ambiguity?

## Method

Connect neighboring DWR points in real space, project each line onto both axes at two scales, and compare independently surveyed and bounded areas.

## Measured

Cross-section identity, support, projection sensitivity, 2 ft and 3 ft area tests.

## Results

Of 302 soundings, 278 passed the joint spatial assignment to 185. The 4 m links produced 22 independent lines. Thirteen met the 2 ft measurement rules on both axes, at two normal scales and under all three proximity radii. The directly supported area was at least 19% to 76% below the archived area across these locations.

Near 634 m the original full-axis normal gave 81 versus 180 ft² at 2 ft and 151 versus 240 ft² at 3 ft. The measured surface widths were 64 and 74 ft, compared with 58 and 61 ft in the archive. At this location the geometry appears wider and shallower. This was the only common direct 3 ft section.

With independently bounded high land and no second trough, all 13 retained a discrepancy above 10% at 3 ft, covering all three reach thirds. Allowing an undetected channel-floor-depth trough leaves just four, near 634, 761, 880 and 1,066 m. The extreme assumption lacks a passing location in the upstream third.

The first independent line was 84 m along the channel, more than 60 m downstream of the gauge projection. The unmatched near-gauge profiles remain separate observations.

## Physics

The measured low-water area is smaller even if the apparent channel width is similar or larger. Many unresolved banks and the strong side-trough sensitivity limit a whole-channel correction.

## Prediction

No pressure, forecast or competitor result. The proximity settings test repeatability using one survey.

## Decision

Proceed to a limited sensitivity experiment separating storage and resistance, with a more restrictive subset as a control. Keep the original bed and all released settings.

## Limitations

Several geometric checks reuse the same soundings. Agreement across projections tests robustness but provides no additional independent dates.

## Reproduction

Run tp_track_check.py on the files from tp_sweep_sources.py. Cross-line links list actual point IDs or their common fractions, preserving all failed support tests.

## Record history

- 2026-12-29 · Registered before inspecting the new numerical results.
- 2026-12-29 · Preserved physical survey identity across all projections. One direct 3 ft line supports a localized trial.

[Evidence and original files](https://tripofisch.com/sturgeon/lab-notebook/montezuma-tom-paine-tracks-20261229.html#evidence) · [Record](https://tripofisch.com/sturgeon/lab-notebook/records/montezuma-tom-paine-tracks-20261229.json)
