# Does a model that rarely shows water actually locate the low channel?

[Sturgeon lab notebook](https://tripofisch.com/sturgeon/lab-notebook/hope216-moderate-wet-20261230.html) · Bay-Delta water pathways · 2026-12-30 · completed

The nominally accurate dry prediction recovered almost none of the measured water. Adding a uniform surveyed-width channel did not resolve the location error.

## Question

Does predicted wetness overlap measured water in the fresh low-flow scenes, or does the tiny total score gain disguise an almost dry simulation?

## Method

Use the earlier 25 selected 2020 to 2022 scenes as an already viewed transfer stress. Use the frozen labels without rescreening or training. Separate ordinary scores from water recall, intersection over union, balanced accuracy, predicted-only water and missed water. Compute both cumulative counts and unweighted daily medians for the two optical classifiers. Compare dry everywhere, frozen connected terrain, inferred contact, static water and the measured canal corridor.

Place the section trained on the 27 earlier near-gauge visits symmetrically about the mapped channel as an idealized water ribbon with measured width. This is a single low channel, not a flood route. Keep widths conditional on earlier observations and reject stage extrapolation. Compare the independent monotone width, rectangular width and the fitted section, plus unbuffered centreline contact. Keep levee barriers and require at least half the nominal 30 m pixel area wet. Test stability under a single 10 m cell movement east or west. Restrict the evidence to label agreement with a two-pixel cloud margin as a third diagnostic.

## Measured

Require at least eight valid scenes over two years. Prefer a predictor only if it beats terrain and static water for both optical tests in pooled errors, water intersection over union and balanced accuracy without the best gain, and keeps that advantage under both 10 m shifts. Do not train a new location, width factor or threshold on these data.

## Results

All 25 cases were inside the earlier near-gauge stage limits. The half-unit method found just 14 of 8,995 water observations and the zero-penalty variant found 21. The original terrain found none.

The integrated channel ribbon found 141 water pixels and added 2,288 false wet predictions. Its water overlap was 0.012, compared with 0.355 for the static hydrographic map.

The alternate reflectance screen gave water overlap 0.013 for the ribbon. Restricting to cloud-buffered agreement produced 0.007. No candidate passed both horizontal shift tests.

## Physics

Recovering the correct total number of dry cells does not locate a channel. Surface visibility and the spatial source of the water require separate checks.

## Prediction

The study uses observed conditions or field sections to test a mechanism. It does not measure an issued forecast or performance against a competitor.

## Decision

Preserve water overlap, balanced accuracy and both directions of error with the aggregate. Reject uniform width as a placement rule.

## Limitations

Wet fields, water management, glare and wet vegetation can all disagree with surveyed channel geometry. A centreline offset does not prove a change in location or flow. The later scenes were already seen when this diagnostic was proposed.

The centreline is rasterized on a 10 m grid and scored on 30 m images. A real narrow channel may not dominate an optical pixel.

## Reproduction

Use the Woodland archive and earlier Woodland inputs described in the field guide. Keep raw observations outside the source tree. Pin the input versions and use the listed Python environment.

From the repository root run python -B tools/validation/hope216_moderate_20261230/verify216.py STUDY_CACHE EARLIER_ROOT MODERATE_CACHE with network access disabled. The verifier replays the unchanged controls and checks all study results.

## Record history

- 2026-12-30 · Registered 2026-12-30T16:48:46.214787+00:00 before examining new evidence.
- 2026-12-30 · Completed 2026-12-30T16:57:25.398833+00:00. The common offline replay verified the source and results against preserved inputs. No operational change.

[Evidence and original files](https://tripofisch.com/sturgeon/lab-notebook/hope216-moderate-wet-20261230.html#evidence) · [Record](https://tripofisch.com/sturgeon/lab-notebook/records/hope216-moderate-wet-20261230.json)
