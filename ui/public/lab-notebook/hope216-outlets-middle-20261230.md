# Can terrain predict the middle shoreline from the two outer pictures?

[Sturgeon lab notebook](https://tripofisch.com/sturgeon/lab-notebook/hope216-outlets-middle-20261230.html) · Bay-Delta water pathways · 2026-12-30 · completed

A steady loss of stored volume locates the intermediate 6 April shoreline much better than a steady loss of area. The result fails when the final photograph is nearly dry.

## Question

Without the middle image as an input, does steady loss of volume locate the April shoreline better than steady loss of area or water level?

## Method

Take each consecutive triplet of broad overpasses. Fit both endpoint volumes from common clear QA counts on one training half using the camera footprint method. Interpolate the middle date at its actual fraction of elapsed time. Do not use the middle picture to pick support, levels or parameters. The future endpoint is explicitly required, so this is a chronological interpolation test and cannot demonstrate forecast skill.

Compare four laws under identical measurements. Use linear volume, linear water surface elevation, linear mapped wet area and linear camera counts. Convert area or counts to the nearest attainable stage interval midpoint with explicit tie handling. Preserve dry and wet endpoints. On the central triplet repeat with paired endpoint masks and unresolved disagreements, and with the tighter invalid-edge buffer. Challenge all triplets with 25, 50 and 75 per cent occupancy thresholds, retaining the strict majority as primary. Save all inferred states before checking the middle picture.

Measure missed and excess water on the opposite spatial half, then swap. Compare available alternate optical labels and each half separately. Require a lower total mismatch than all three alternative laws in the central case, no reversal among the available camera rules and transfer to both adjacent triplets before interpreting the constant-rate law as general. Test a synthetic vertical tank, uneven time support, dry end cases and swapped endpoints.

## Measured

Report count and position errors, variation with sensor occupancy and whether transfer fails when no steady decline can be assumed. Compare the middle state with the earlier retrospective consistency result.

## Results

From the outer images and the other spatial half, linear volume missed 954 locations on 6 April. Linear elevation missed 2,310, linear mapped area 3,840 and linear camera count 3,597. The ordering against linear volume survived alternate optical rules and tested thresholds.

On 21 March the same four methods missed 1,773, 1,928, 1,996 and 1,985. On 22 April they missed 6,556, 3,500, 2,938 and 4,144. Linear volume lost the latter comparison on both halves.

Thirty training fits generated 120 frozen interpolated states. The actual elapsed fraction, dry endpoints, flat-walled storage, ties and swapped endpoint order all passed separate checks.

## Physics

Preserving the volume change can explain an apparent acceleration in exposed area. A straight line to a much later dry photograph can underestimate earlier removal.

## Prediction

The study compares historical development records and explicit sensitivity cases. Issued forecasts and competitor models were outside this test.

## Decision

Use this as an independent temporal consistency check within the already opened event. Test water-limited depletion before extending interpolation across the final low-water period.

## Limitations

Development pictures and measurements were open in previous studies. The last view can arrive after most available water has gone. A future image is unavailable to an issued prediction.

Every interpolation requires the future endpoint. The target image was omitted from that interpolation, but the event had been studied earlier. These scores do not measure future prediction skill.

## Reproduction

Use the New Hope terrain, public weather and historical event inputs and the separate Twitchell meter files documented in the field guide. Keep raw observations outside the source tree. Pin the input versions and use the listed Python environment.

From the repository root run python -B tools/validation/hope216_outlets_20261230/verify216.py SURVEY_CACHE EVENT_CACHE with network access disabled. The verifier replays the unchanged controls and checks all study results.

## Record history

- 2026-12-30 · Registered 2026-12-30T18:50:57.321280+00:00 before examining new evidence.
- 2026-12-30 · Completed 2026-12-30T18:58:28.530350+00:00. The common offline replay verified the source and results against preserved inputs. No operational change.

[Evidence and original files](https://tripofisch.com/sturgeon/lab-notebook/hope216-outlets-middle-20261230.html#evidence) · [Record](https://tripofisch.com/sturgeon/lab-notebook/records/hope216-outlets-middle-20261230.json)
