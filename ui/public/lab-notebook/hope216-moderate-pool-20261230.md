# Is the open water separate from the low-flow path?

[Sturgeon lab notebook](https://tripofisch.com/sturgeon/lab-notebook/hope216-moderate-pool-20261230.html) · Bay-Delta water pathways · 2026-12-30 · completed

Most clear water in the later pictures lay far from the mapped Tule Canal. A frequency map helped the total score but did not pass the transfer checks.

## Question

Which mapped water bodies explain the 25 later images, and can a persistent pool be displayed without claiming it carries channel flow?

## Method

Inspect the individual names and feature classes of mapped water polygons, centreline and wetland features within the earlier grid. Report scores separately inside 30, 100 and 300 m distance bands from the mapped Tule Canal. Do not move a branch or count a mapped polygon as hydraulically connected.

Fit an occurrence-only mask from pre-2020 images with flow below 50 cubic metres per second. Require a water vote on strictly more than half the clear dates with at least three observations per pixel. Compare daily counting with each separate year given equal influence. Include a stricter variant requiring at least 75 percent occurrence, a variant supported by a mapped hydrographic polygon and a variant using only the mapped surface-water wetland class. Preserve the earlier fixed poses and barriers. Fit only on QA, then compare both satellite labels and their cloud-buffered agreement on the previously evaluated low-flow scenes.

For the purely mapped alternatives use USGS water bodies, mapped freshwater pond or riverine wetlands, and intersection of those two definitions. Also compare a seasonal display retaining the measured connected-stage prediction wherever it was positive. Such display estimates do not create exchange or storage, even when drawn over a separate marsh.

## Measured

Require less pooled error, higher water IoU and higher balanced accuracy than both existing terrain and static water, gains remaining after removing the best total gain and no seasonal regression in each test. Check 2023 low flows on the earlier federal stage record separately with no fitting. Only consider an occurrence overlay if it passes both periods and all metrics. Report overlap with the actual canal separately.

## Results

Of the 8,995 later primary waters, 8,619 were beyond 300 m from the canal and just 141 were within 30 m.

Using a majority of clear earlier ordinary days reduced later errors from 8,995 for terrain to 4,308. Water overlap improved to 0.551. Static hydrography gave 10,044 errors and overlap 0.355.

On nine already seen ordinary dates in 2023, majority occurrence missed 5,806 versus 7,049 for static water. Balanced accuracy nevertheless fell from 0.641 to 0.627. No display alternative passed.

## Physics

Standing water or another waterway can dominate an optical frame while the main canal occupies very few pixels.

## Prediction

The study uses observed conditions or field sections to test a mechanism. It does not measure an issued forecast or performance against a competitor.

## Decision

Do not give persistent wetness a hydraulic role. Identify each water body independently of its apparent improvement.

## Limitations

The 2020 to 2022 scenes have already been examined. A successful display mask can still conceal mistakes in the flow model. Wet vegetation can be mistaken for dry land and fixed polygons can miss managed marshes.

A historical occurrence mask has no timing, depth or direction. It can conceal deficits at the measured channel.

## Reproduction

Use the Woodland archive and earlier Woodland inputs described in the field guide. Keep raw observations outside the source tree. Pin the input versions and use the listed Python environment.

From the repository root run python -B tools/validation/hope216_moderate_20261230/verify216.py STUDY_CACHE EARLIER_ROOT MODERATE_CACHE with network access disabled. The verifier replays the unchanged controls and checks all study results.

## Record history

- 2026-12-30 · Registered 2026-12-30T16:49:46.620675+00:00 before examining new evidence.
- 2026-12-30 · Completed 2026-12-30T16:57:25.398833+00:00. The common offline replay verified the source and results against preserved inputs. No operational change.

[Evidence and original files](https://tripofisch.com/sturgeon/lab-notebook/hope216-moderate-pool-20261230.html#evidence) · [Record](https://tripofisch.com/sturgeon/lab-notebook/records/hope216-moderate-pool-20261230.json)
