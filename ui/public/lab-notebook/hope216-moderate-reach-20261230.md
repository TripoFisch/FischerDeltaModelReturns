# Can the named reach resolve the uncertain station bank?

[Sturgeon lab notebook](https://tripofisch.com/sturgeon/lab-notebook/hope216-moderate-reach-20261230.html) · Bay-Delta water pathways · 2026-12-30 · completed

Identifying the named canal preserved a real historical gain, along with a large missed-water problem on the newly examined low flows.

## Question

Why does the direct station footprint fail, and does an independently identified channel polygon define a stable comparison?

## Method

Identify the exact margin, contact rule and neighboring station cells that cause the rejection. Never move an observation. Instead use the pre-existing identified hydrographic polygon for Tule Canal. Require every unmasked part of this polygon to share a single component and require at least half its area to remain after each barrier uncertainty. Reject if it ever touches the Sacramento component or if the station is in another visible component. A blocked station remains flagged. Compare four and eight neighbors, margin zero through 20 metres, requiring common contact under all six variants.

Use only complete 30 m pixels that survive all tests, and report the rejected gauge test separately. Apply the previous scope and conservative score gates without modification. Keep the aggregate unfiltered controls identical. Test broken toy networks where source and competitor areas merge and where a single anchor is split.

## Measured

A success identifies the location of an independently mapped reach, not a verified hydraulic connection to an uncertain gauge. A location cannot be promoted from a change in attribution. Reject any physics inference if no stable domain survives.

## Results

A 20 m barrier margin blocked four of the eight shifted station positions. The exact location and at least 91.7% of the Tule Canal polygon remained in one component, separated from the Sacramento under all six geometries.

Of 6,600 optical pixels, 3,446 stayed entirely in this component. In earlier winter tests, primary errors fell from 25,103 to 12,637 across 130,018 observed pixels. The earlier switch missed 14,822. Moderate errors fell from 5,779 to 4,245.

The rate of false water fell from 26.4% to 6.2% among dry observations. The missed share of actual water rose from 6.3% to 16.2%. On the 2023 stress test the corresponding counts changed from 11,611 to 1,596 false wet and 2,361 to 4,898 missed wet.

On the 25 later low-flow dates, the primary method found 14 of 3,620 water observations and added 12 false wet pixels. None of these dates verified moderate flow.

## Physics

Channel identity matters independently of optical fit. The retained area cannot verify water that appears elsewhere, and a dry pixel need not be an empty channel.

## Prediction

The study uses observed conditions or field sections to test a mechanism. It does not measure an issued forecast or performance against a competitor.

## Decision

Keep the complete-pixel reach diagnostic and the full-window controls for future experiments. Do not promote the contour or override the earlier station veto.

## Limitations

The regulator and any unobserved crossings are not surveyed here. Preserving score masks for research does not set an operational boundary.

This is a retrospective spatial diagnostic developed after inspecting the first scores. It does not prove the physical domain, flow timing or a forecast gain.

## Reproduction

Use the Woodland archive and earlier Woodland inputs described in the field guide. Keep raw observations outside the source tree. Pin the input versions and use the listed Python environment.

From the repository root run python -B tools/validation/hope216_moderate_20261230/verify216.py STUDY_CACHE EARLIER_ROOT MODERATE_CACHE with network access disabled. The verifier replays the unchanged controls and checks all study results.

## Record history

- 2026-12-30 · Registered 2026-12-30T16:53:34.946876+00:00 before examining new evidence.
- 2026-12-30 · Completed 2026-12-30T16:57:25.398833+00:00. The common offline replay verified the source and results against preserved inputs. No operational change.

[Evidence and original files](https://tripofisch.com/sturgeon/lab-notebook/hope216-moderate-reach-20261230.html#evidence) · [Record](https://tripofisch.com/sturgeon/lab-notebook/records/hope216-moderate-reach-20261230.json)
