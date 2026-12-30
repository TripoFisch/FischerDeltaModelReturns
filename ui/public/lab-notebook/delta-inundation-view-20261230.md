# Do flooded cells reach the browser at their real terrain locations?

[Sturgeon lab notebook](https://tripofisch.com/sturgeon/lab-notebook/delta-inundation-view-20261230.html) · Bay-Delta water pathways · 2026-12-30 · completed

All floodplain markers reached the local Chromium canvas on the corrected grid, including when the permanent shoreline excluded them. Dry frames cleared the water.

## Question

Does the final drawing path respect changing storage and preserve release locations?

## Method

Exercise the map drawing path on the compute server in a browser using the controlled wetting sequence and the corrected geographic inputs.

## Measured

Count all visible storage centres and test layer switches, duplicate suppression and return to dry conditions.

## Results

The test covered 3,099 floodplain cells and ten ordinary pools. It switched among six display layers at eight modeled times and then returned directly to the dry start, giving 54 layer and time checks.

The first two frames had zero wet centres. The later sequence reached 2,749 at step 120, then 2,745 at the final step. Returning to the first frame gave zero markers and no residual water pixels in all six layers.

Every active marker arrived once at the expected point. The separate release remained at its intended location despite failing the ordinary shoreline check.

## Physics

The browser reads the volume threshold separately from ambient particles and keeps tracer coordinates unchanged.

## Prediction

Rendering matches the computed water inventory. The test uses a controlled pulse and cannot verify the timing of a real flood.

## Decision

Retain the conditional map and corrected coordinates. Keep floodwater separate from the permanent shoreline.

## Limitations

Chromium used the actual map drawing function and particle canvas under a fixed camera. The water-quality values were controlled inputs. No public map, live data or basemap was accessed.

## Reproduction

Build draw.mjs with the same UI dependencies, then run check.py in the offline Chromium environment. See the attached steps and controlled pulse fixture.

## Record history

- 2026-12-30 · Registered before evaluation.
- 2026-12-30 · Retain the conditional map and corrected coordinates. Keep floodwater separate from the permanent shoreline.

[Evidence and original files](https://tripofisch.com/sturgeon/lab-notebook/delta-inundation-view-20261230.html#evidence) · [Record](https://tripofisch.com/sturgeon/lab-notebook/records/delta-inundation-view-20261230.json)
