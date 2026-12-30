# Is one gauge being scored on another river?

[Sturgeon lab notebook](https://tripofisch.com/sturgeon/lab-notebook/hope216-moderate-domain-20261230.html) · Bay-Delta water pathways · 2026-12-30 · completed

More than half the later water observations came from a separately mapped Sacramento River polygon. The apparent low-flow gain reversed on the gauge side.

## Question

How much of this window belongs to Sacramento River or other channels instead of the measured bypass?

## Method

Inspect intersecting USGS flow lines and hydrography polygons in the earlier EPSG 32610 grid. Assign a polygon to a named flow only on a verified feature identifier match or positive line length inside the polygon, never nearest name alone. If multiple names occur, mark it ambiguous. Report areas, distances from the verified gauge coordinates and whether those coordinates lie inside a matched polygon. Use four-face components with mapped levees and embankments removed as a separate domain test.

Define a same-domain mask before scoring using the gauge-side barrier component and omit only confirmed other named channels. Compare this with the unmodified complete grid, a separate other-river mask, and the 300 m mapped Tule corridor as a proximity diagnostic. Retain all original scores. Use the training folds, later ordinary seasons and the 2023 stress seasons separately. Do not fit any new stage rule. Compare fixed original terrain, static map and prior occurrence map at low flow. Report how much wet water lies outside the gauge component and in other named areas.

## Measured

A claim of wrong spatial attribution requires both an independent hydrographic link and clear spatial separation from the gauge. Preserve overlap and ambiguous area. Retain high-flow results in the original score. Do not use eligibility changes as evidence of model improvement.

## Results

USGS feature keys tie three flow lines to the Tule Canal polygon and one to the Sacramento River polygon. The station is 6.66 m from the nearest Tule Canal polygon edge and 1,003 m from the Sacramento River polygon.

The original window contains 6,600 pixels. The baseline station-side component covers 3,525, and the separate river covers 254. Of 8,995 later primary water observations, 5,208 were on the separate river.

Inside the station-side component the earlier occurrence map made 3,764 mistakes versus 3,632 for terrain. Its apparent 4,687 pixel advantage across the full window was therefore misleading.

## Physics

Forcing a levee-separated river with the measured bypass level is not justified. The named flow lines and barriers locate two different water bodies.

## Prediction

The study uses observed conditions or field sections to test a mechanism. It does not measure an issued forecast or performance against a competitor.

## Decision

Retain the whole-window evidence and add a separate diagnostic of attribution. Never count a different river as a hydraulic improvement.

## Limitations

A surface-water line through a polygon is evidence of location, not a guaranteed operational connection. The absence of a mapped levee gap is not proof that a culvert is closed. No model domain or live scoring changes.

The original transformed Sacramento feature failed a topology check. The companion audit confirms unchanged local masks. The window is not a complete map of levee operations.

## Reproduction

Use the Woodland archive and earlier Woodland inputs described in the field guide. Keep raw observations outside the source tree. Pin the input versions and use the listed Python environment.

From the repository root run python -B tools/validation/hope216_moderate_20261230/verify216.py STUDY_CACHE EARLIER_ROOT MODERATE_CACHE with network access disabled. The verifier replays the unchanged controls and checks all study results.

## Record history

- 2026-12-30 · Registered 2026-12-30T16:50:36.569843+00:00 before examining new evidence.
- 2026-12-30 · Completed 2026-12-30T16:57:25.398833+00:00. The common offline replay verified the source and results against preserved inputs. No operational change.

[Evidence and original files](https://tripofisch.com/sturgeon/lab-notebook/hope216-moderate-domain-20261230.html#evidence) · [Record](https://tripofisch.com/sturgeon/lab-notebook/records/hope216-moderate-domain-20261230.json)
