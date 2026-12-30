# Can a steady volume loss look like a reversal in area?

[Sturgeon lab notebook](https://tripofisch.com/sturgeon/lab-notebook/hope216-outlets-hypsometry-20261230.html) · Bay-Delta water pathways · 2026-12-30 · completed

The mapped geometry can make the water-covered area retreat 2.32 times faster during the second April interval at exactly the same volume loss.

## Question

When identical floodplain pixels and a single water level are required across both halves, does an unchanging discharge explain the shape of the apparent April retreat?

## Method

Use only the three previously opened common scenes, exact camera intersections, an occupancy majority and the one-quarter and three-quarter sensitivity tests. Require one common volume per date across the disjoint halves simultaneously. Intersect their attainable count intervals, first exactly and then allowing unresolved QA and LEDAPS disagreements. If incompatible, compute the least additional count tolerance per half and date to permit a single linear volume trajectory. Test the fixed comparison without tuning and quantify the difference.

Use the center of the admissible constant-rate and initial-volume intervals only as a retrospective feasibility witness. Recompute mapped wet area, remaining water, surface elevation, effective storage derivative and observed count changes for any chosen trajectory. Inspect both false wet and missed wet from each label. Contrast the same stored volumes with a vertical-walled tank of equal starting area and with linear interpolation of the two terminal mapped areas. Include checks of elapsed time, strictly monotone declining water volume, unchanged slope on vertical walls and a synthetic sloping floodplain where a constant rate produces different rates of shoreline contraction.

Keep the full geometry fixed across hypotheses. Report how much of the observed area acceleration would occur without any hydraulic change. Under the joint uncertainty scenario evaluate the full range of compatible constant rates. A fit of footprint counts does not authorize a discharge estimate.

## Measured

Determine whether a nonuniform retreat in the images is diagnostic of varying extraction. Show what the same-volume comparison can and cannot explain on each image support.

## Results

A single trajectory for both spatial halves admits constant rates between 8.73 and 8.89 m³/s when only classification disagreements are free. A stricter two-pixel guard still permits 8.75–8.88. A quarter-occupancy sensitivity changes the result and the buffered version then requires 12 extra count differences per half and date.

One interior example drops through 23.98, 18.59 and 6.08 km² of mapped wet ground. The recession increases from 0.337 to 0.782 km²/day. A vertical-walled tank with identical volumes keeps the same area.

The middle predicted footprint is 3,167 pixels above a straight decline in area, close to 3,168 for QA and 3,142 for LEDAPS. The example still misses 935 QA locations in that picture.

## Physics

Different amounts of previously shallow ground become exposed per cubic metre as stage falls. A rapid shoreline change need not require a faster sink.

## Prediction

The study compares historical development records and explicit sensitivity cases. Issued forecasts and competitor models were outside this test.

## Decision

Retain the volume-area conversion and require a test omitting the middle image. Do not use the internally compatible rates as an inferred outlet history.

## Limitations

Requiring one head everywhere can hide partitioned pools and drainage delays. No measured stage or pump record in the district has been added to this retrospective consistency check.

All three photos contribute to this feasibility example. The existence of a trajectory does not prove it occurred.

## Reproduction

Use the New Hope terrain, public weather and historical event inputs and the separate Twitchell meter files documented in the field guide. Keep raw observations outside the source tree. Pin the input versions and use the listed Python environment.

From the repository root run python -B tools/validation/hope216_outlets_20261230/verify216.py SURVEY_CACHE EVENT_CACHE with network access disabled. The verifier replays the unchanged controls and checks all study results.

## Record history

- 2026-12-30 · Registered 2026-12-30T18:48:38.942221+00:00 before examining new evidence.
- 2026-12-30 · Completed 2026-12-30T18:58:28.530350+00:00. The common offline replay verified the source and results against preserved inputs. No operational change.

[Evidence and original files](https://tripofisch.com/sturgeon/lab-notebook/hope216-outlets-hypsometry-20261230.html#evidence) · [Record](https://tripofisch.com/sturgeon/lab-notebook/records/hope216-outlets-hypsometry-20261230.json)
