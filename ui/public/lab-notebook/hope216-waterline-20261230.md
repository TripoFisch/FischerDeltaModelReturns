# Can the flood water itself explain the station mismatch?

[Sturgeon lab notebook](https://tripofisch.com/sturgeon/lab-notebook/hope216-waterline-20261230.html) · Bay-Delta water pathways · 2026-12-30 · completed

The laser samples lie too far from the gauge to treat their median as a collocated reading.

## Question

Do both flight strips independently resolve an along-channel or cross-floodway gradient large enough to explain the half-metre offset from the local stage reading?

## Method

Use the same 12 March returns, widths, clock alternatives, transform and station coordinates. Pool unwithheld water returns on the registered plateau as 10 m medians, then aggregate to 100 m medians using at least three occupied cells per square. Weight every square equally. Preserve both flights as separate folds.

Fit a robust plane per flight with slopes measured in metres per kilometre east and north. Compare its prediction on the other flight against both the unmodified gauge and an all-square training median. Also compare a plane with measured gauge anchor and a north-only free fit. Assess common-envelope coverage and station distance. Check that a uniform level fitted through the same code has zero gradient.

Summarize aggregate 100 m column and row levels, near-station support and residuals for independent overlaps. If the coverage is one-sided or a step is suggested, contrast a two-reach split at the middle of the fixed 1.98 km window. Do not optimize the partition against residuals.

## Measured

Require the free plane to reduce held-flight median absolute error against both flat controls in both directions and both fitted water levels within 0.12 m of the gauge with multiple directly observed squares within 200 m. A change of slope direction between fitted strips counts against transfer. Retain unsupported alternatives and report the envelope and extrapolation.

## Results

The two flights provided 110 and 50 occupied 100 m squares after requiring at least three occupied ten-metre cells. The nearest square centres were 718 and 674 m from the gauge. Neither reached within 200 m.

A robust plane rose 0.440 and 0.477 m per kilometre northward. Projecting these planes to the station yielded 7.588 and 7.511 m, outside the 0.12 m band.

On the other strip the free planes missed by a median absolute 5.3 and 9.7 cm, against 9.5 and 5.5 cm for a constant. A simple division at mid-window gave 6.0 and 4.7 cm.

## Physics

The spatial variation repeats in broad outline. Forcing the plane through the gauge did worse than splitting into two reaches, but the observed points lie to the west of the station.

## Prediction

An overlapping strip is a spatial consistency test within one flood, not a new event.

## Decision

Reject a uniform gradient anchored to one point. Inspect independent maps before attributing a level change to a structure.

## Limitations

The source surveys overlap in space and acquisition time, so this tests spatial consistency within one event. Laser height and classification can be influenced by roughness, sampling and vegetation. No inference of flow direction, channel bed or effective bathymetry without independent support.

The reference is outside the sampled western corridor. Extrapolation, classification and changing surface roughness limit attribution.

## Reproduction

Use the Woodland archive and earlier Woodland inputs described in the field guide. Keep raw observations outside the source tree. Pin the input versions and use the listed Python environment.

From the repository root run python -B tools/validation/hope216_margin_20261230/verify216.py STUDY_CACHE EARLIER_ROOT with network access disabled. The verifier replays the unchanged controls and checks all study results.

## Record history

- 2026-12-30 · Registered 2026-12-30T16:12:41.011201+00:00 before examining new evidence.
- 2026-12-30 · Completed 2026-12-30T16:21:14.933261+00:00. The common offline replay verified the source and results against preserved inputs. No operational change.

[Evidence and original files](https://tripofisch.com/sturgeon/lab-notebook/hope216-waterline-20261230.html#evidence) · [Record](https://tripofisch.com/sturgeon/lab-notebook/records/hope216-waterline-20261230.json)
