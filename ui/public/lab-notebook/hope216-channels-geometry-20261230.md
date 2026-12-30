# How wide is the water in an optical pixel?

[Sturgeon lab notebook](https://tripofisch.com/sturgeon/lab-notebook/hope216-channels-geometry-20261230.html) · Bay-Delta water pathways · 2026-12-30 · completed

The field-width ribbon alone misses water outside the banks and places some flowing width on ground with no clear optical water signal.

## Question

Can measured hydraulic geometry on the actual channel line place the visible water more accurately than a binary channel or an all-dry flood shelf?

## Method

Carry the six-variant channel separation check from the previous reach study onto the native 10 m grid shifted 5 m east and north. Require all original cells touched by a sensor pixel to belong to the stable footprint. Compare the full reach, a strip within 100 metres of the named centreline, and its section downstream of the stored model start. Retain the nearest 100 m downstream segment separately, as it matches the survey offset class. Reject masks if the station is outside the frame or the other river overlaps.

Use the exact geometry of the named canal and a 2 m regular lattice inside each 10 m pixel. Predict open water when at least 13 of 25 points fall inside the line buffer. Compare the mapped hydrographic polygon and binary connected terrain. First force widths using the unmodified channel fitter trained on the 27 earlier near-gauge visits. Keep the fitted law as reference and the earlier descriptive joined alternative as a control. Separately compare widths obtained from measured stage, a rectangular median width, survey widths clipped to the mapped footprint, the exact map without a width fit and the direct power law. Report any cases outside the field support and never force a channel to be wet at zero flow.

Use the original connected-terrain prediction and earlier calibrated contact mask as separate broad flood controls. Do not subtract wet pixels to make a budget. Compare a separate narrow-channel fill only where the stage-supported ribbon actually intersects the mapped canal. No free hand shifting, aligning to observed water or fitting to later imagery. Stress a ten-metre shift in each direction and a subcell phase. Check ties and inferred shoreline on a synthetic straight and curved reach.

## Measured

Require paired area and shape scores for both 10 m green versus near infrared and green versus coarser shortwave infrared. Report the coarse delivered water class separately. Require lower total error and increased intersection over union against static water and stage on the common comparison, no larger false-wet or missed-wet rates than the width-law control and no regression at high flow. Report cases where zero predicted water makes precision undefined. Keep only independently supported improvements.

## Results

The stable comparison contains 30,640 ten-metre cells, with 989 along the lower channel and 86 next to the first 100 m of modeled line. The hydrographic and sensor grids differ by half a cell in both axes.

On 7,883 usable lower channel samples from earlier dates the original fitted width produced 3,338 mismatches. The observed-stage profile gave 3,279. Connected elevation produced 595 and the earlier stage-contact alternative gave 415.

Synthetic straight, bent, translated and half-offset grids passed the geometry checks. No horizontal movement was selected from these comparisons.

## Physics

A channel width measured across moving water and the visible portion of a shallow vegetated channel need not coincide. Bank inundation also extends beyond the channel.

## Prediction

The study uses observed conditions or field sections to test a mechanism. It does not measure an issued forecast or performance against a competitor.

## Decision

Keep channel geometry and modeled transport distinct from the bank visibility calculation. Do not force a continuously visible channel on this evidence.

## Limitations

The inner optical sample is not a direct flow cross section. Reflected light varies with vegetation, mixed banks, suspended sediment and atmosphere. No operational hydraulic settings are changed.

The lateral footprint uses two-metre sub-samples. The station alignment and moving section offsets are uncertain. A surface measurement cannot identify an unmeasured submerged bank.

## Reproduction

Use the Woodland archive and earlier Woodland inputs described in the field guide. Keep raw observations outside the source tree. Pin the input versions and use the listed Python environment.

From the repository root run python -B tools/validation/hope216_channels_20261230/verify216.py STUDY_CACHE EARLIER_ROOT MODERATE_CACHE CHANNEL_CACHE with network access disabled. The verifier replays the unchanged controls and checks all study results.

## Record history

- 2026-12-30 · Registered 2026-12-30T17:07:44.303858+00:00 before examining new evidence.
- 2026-12-30 · Completed 2026-12-30T17:31:03.696956+00:00. The common offline replay verified the source and results against preserved inputs. No operational change.

[Evidence and original files](https://tripofisch.com/sturgeon/lab-notebook/hope216-channels-geometry-20261230.html#evidence) · [Record](https://tripofisch.com/sturgeon/lab-notebook/records/hope216-channels-geometry-20261230.json)
