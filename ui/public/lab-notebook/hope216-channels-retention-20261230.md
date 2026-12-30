# Do earlier flooded surfaces explain the water missed on the next pass?

[Sturgeon lab notebook](https://tripofisch.com/sturgeon/lab-notebook/hope216-channels-retention-20261230.html) · Bay-Delta water pathways · 2026-12-30 · completed

Keeping prior optical water after a drop in river level adds substantially more false water than it recovers.

## Question

Does retaining observed water only after a stage decrease improve the later optical results without flooding newly dry ground?

## Method

Use only the 26 already opened overpasses. Carry the last usable earlier image within 30 days and the same season forward only when its measured level is higher. Keep current contact predictions everywhere else.

Compare every previously wet cell, a restriction to mapped marsh, and a restriction to enclosed terrain outside the current connected area. Never use a later label to create a prediction. Compute missing-support and paired rates with the original current optical labels.

## Measured

Measure lower-channel and whole-area false wet and missed wet counts against the original candidate. Count unsupported and active dates. Separate early exploratory and later exploratory results.

Report both infrared indicators, dates dominating gains and losses, and a one-date removal. Keep research-only even if the change helps.

## Results

Within the same winter, five earlier and seven later dates had a higher usable predecessor no more than 30 days before them. Five earlier and four later dates lacked any qualifying recent predecessor before the level check.

On later reach observations the permissive carryover reduced misses from 18,514 to 7,970 but raised false wet from 16,709 to 46,462. That added 19,209 errors. A marsh-only restriction added 9,536.

Earlier reach errors rose by 37,140 and 15,430 under the same alternatives. The terrain depression rule produced no classification changes. The lower corridor also worsened with both retention rules.

## Physics

Fields visible under high water often drain or lose surface visibility by the next pass. Closed cells in the lidar grid do not represent enough depressions to resolve these observations.

## Prediction

The study uses observed conditions or field sections to test a mechanism. It does not measure an issued forecast or performance against a competitor.

## Decision

Reject the optical carryover and marsh-only shortcuts. Examine elevation support and recent hydrographs before attributing an individual low-flow miss to trapping.

## Limitations

The previous image records surface reflectance, not water depth or pump operation. Carryover is a diagnostic ceiling conditioned on that image, not a water balance. The later dates have already been opened.

The depression calculation uses the median of the original one-metre terrain samples. An initial attempt to use a masked surface failed its finite-elevation check. Missing bed information cannot be recovered by retaining all earlier water.

## Reproduction

Use the Woodland archive and earlier Woodland inputs described in the field guide. Keep raw observations outside the source tree. Pin the input versions and use the listed Python environment.

From the repository root run python -B tools/validation/hope216_channels_20261230/verify216.py STUDY_CACHE EARLIER_ROOT MODERATE_CACHE CHANNEL_CACHE with network access disabled. The verifier replays the unchanged controls and checks all study results.

## Record history

- 2026-12-30 · Registered 2026-12-30T17:21:39.362476+00:00 before examining new evidence.
- 2026-12-30 · Completed 2026-12-30T17:31:03.696956+00:00. The common offline replay verified the source and results against preserved inputs. No operational change.

[Evidence and original files](https://tripofisch.com/sturgeon/lab-notebook/hope216-channels-retention-20261230.html#evidence) · [Record](https://tripofisch.com/sturgeon/lab-notebook/records/hope216-channels-retention-20261230.json)
