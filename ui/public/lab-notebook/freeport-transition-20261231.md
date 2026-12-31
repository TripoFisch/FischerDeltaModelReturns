# Can a gradual fallback after the first week protect short-term skill?

[Sturgeon lab notebook](https://tripofisch.com/sturgeon/lab-notebook/freeport-transition-20261231.html) · Forecast scoring · 2026-12-31 · completed

A gradual fallback protected the first week's actual predictions, yet earlier starts lost flow accuracy at nine of ten gauges in week two. The test also exposed a way the historical weekly water-level score could change without any change in that week's water.

## Question

What happens if confidence in the supplied inflow fades only after seven or ten days?

## Method

Keep every original setting for seven days, then phase in the pre-launch 25-hour mean over either twelve or twenty-four hours. A third case starts after ten days and transitions over one day. Use the six fixed launches and change no other prescribed input.

Test 18 complete hydraulic replays against the six original controls. Require the earlier source, water, gate commands and station values, unchanged, before the declared divergence. Retain all original active-volume and closed-tip tests.

After the first weekly RMS equality check failed, keep the rejection. Before inspecting individual results, register a comparison of the historical complete-launch stage offset and a separate offset computed for each week. Require identical direct values and explain every centered-score difference algebraically.

## Measured

Matched discharge and centered stage RMS errors, strong direction misses, earliest changed input step, station comparisons through divergence and the exact decomposition of weekly stage scores.

## Results

All 18 solutions met the active hydraulic checks. Every source was identical for the first 2,016 or 2,880 five-minute steps as declared. All first-week quarter-hour station levels and flows agreed exactly.

Of 357 first-week stage comparisons across starts, sites and positions, 350 changed under the original scoring rule. The largest RMS difference was 11.65 cm. The complete-launch mean shifted when week two changed. After subtracting the weekly mean in the separate diagnostic, every unchanged first week scored identically. Both conventions agreed over full launches.

With later starts pooled, all three alternatives reduced second-week discharge error at the ten supported locations. Freeport RMS flow error was 160.65 m³/s against DSM2 at 160.70 on the original input. The three conditional changes gave 101.83, 102.35 and 139.85 respectively. They raised the original centered-stage error at eight, eight and ten locations.

For November 19 the twelve-hour transition after day seven reduced Freeport week-two error from 304.55 to 76.71 m³/s. Sutter fell from 64.89 to 38.11, Steamboat from 68.41 to 28.37 and the main stem above the Delta Cross Channel from 170.26 to 57.38.

Removing that launch reversed the Freeport gain. Error went from 61.99 to 108.82 m³/s and seven of nine supported flows worsened. In the two earlier starts all three alternatives worsened nine of ten pooled flows. No alternative passed under either centering convention.

## Physics

The submitted upstream flow can overwhelm errors in the local channel split. Replacing a valid falling or rising river schedule with a stale mean also propagates a large error. A single forecast horizon is insufficient to decide which condition applies.

## Prediction

Full-window centering is useful for some shape checks, but it cannot establish whether the first week's physical predictions changed. A forecast comparison should identify the rating datum, averaging window, source issue and coverage before ranking late improvements.

## Decision

Reject the three time-only fallback changes. Preserve the original stage-score failure and separate within-week check. Test revised supply forecasts using independent issue and receipt evidence before considering any promotion.

## Limitations

This is a development sensitivity motivated by known November errors. The inherited schedule may contain information unavailable at launch. Modified inputs do not constitute direct DSM2 victories.

The alternative stage metric is an explanatory diagnostic. It can suppress real weekly changes in mean water level and is not an absolute accuracy measure.

## Reproduction

Run source_taper.py, grade_taper.py and verify_taper.py on the six archived controls in reproduction.md. Retain the original and supplemental centering definitions.

## Record history

- 2026-12-31 · Registered the protocol before opening new results.
- 2026-12-31 · The original first-week score control failed after hydraulic prefix checks passed. Register both fixed- and within-week-centering diagnostics before reviewing individual differences. No parameter, start or release change.
- 2026-12-31 · Reject the three time-only fallback changes. Preserve the original stage-score failure and separate within-week check. Test revised supply forecasts using independent issue and receipt evidence before considering any promotion.

[Evidence and original files](https://tripofisch.com/sturgeon/lab-notebook/freeport-transition-20261231.html#evidence) · [Record](https://tripofisch.com/sturgeon/lab-notebook/records/freeport-transition-20261231.json)
