# Does the county waterway beside the rice checks connect to a known channel?

[Sturgeon lab notebook](https://tripofisch.com/sturgeon/lab-notebook/hope216-fields-path-20261230.html) · Bay-Delta water pathways · 2026-12-30 · completed

Ordinary endpoint matching did not connect the field waterway to Tule Canal.

## Question

Can we trace an actual cartographic path from the fixed field edge to the named canal without inventing crossings?

## Method

Register the candidate as the county waterway within ten metres of the 370 m anchor, independent of other paths. Compare coverage within 5, 10 and 20 m along 37 pixel centers. Keep endpoint versus interior contacts explicit. Compare with federal ditch and named channel lines and the two distinct sides of the independent field map. Include all other measured line segments at least one hectare from earlier records as controls.

Use county and federal networks separately and together. Identify connections in the existing geometry using shared ends within one metre for the conservative path and simple planar crossings only as a permissive alternative. Test 5 m, 10 m and 30 m endpoint gaps as sensitivities. Check actual intersection of proposed links with mapped barriers and roads. Check endpoint direction metadata and clipped extent. Seek public county layer descriptions for feature scale and meaning, with no other infrastructure details.

## Measured

Report route reachability, minimum gap and route lengths where they exist. Compare barrier support, crop map contact and conflicting elevations. No artificial channel, gate or flow shall be added. The procedure must reject a synthetic crossing that is not noded, disconnected endpoints exceeding tolerance, and false diagonal shortcuts.

## Results

The county alignment spans about 4.85 km. At the field line, the median offset is 5.32 m. All 37 sampled positions are within 10 m.

Neither separate nor combined networks gave a path at 1, 5 or 10 m, even when treating geometric crossings as connections. At 30 m the combined endpoint route spans 6.44 km. Allowing crossings shortens it to 4.10 km.

Both permissive paths bridge a 27.16 m gap and intersect four mapped road lines. Neither has a mapped gate on the route. Synthetic controls distinguish endpoint connections from side crossings.

## Physics

The longer tolerance can join parallel watercourses drawn as separate segments. A crossing on a plan does not set a hydraulic direction.

## Prediction

The study uses observed conditions or field sections to test a mechanism. It does not measure an issued forecast or performance against a competitor.

## Decision

Carry the permissive route forward only as a candidate to check against earlier aerial images. Do not connect the canal in the solver.

## Limitations

Hydrographic connection in plan is not an invert elevation. A line may cross a channel using an unmeasured structure. Investigate field drainage without assigning flow direction or pump status.

Clipping, missing local laterals or unrecorded pipes could hide a connection. No surveyed crossing elevation or operating schedule was established.

## Reproduction

Use the Woodland archive and earlier Woodland inputs described in the field guide. Keep raw observations outside the source tree. Pin the input versions and use the listed Python environment.

From the repository root run python -B tools/validation/hope216_fields_20261230/verify216.py STUDY_CACHE EARLIER_ROOT MODERATE_CACHE CHANNEL_CACHE FIELDS_CACHE with network access disabled. The verifier replays the unchanged controls and checks all study results.

## Record history

- 2026-12-30 · Registered 2026-12-30T17:40:17.070960+00:00 before examining new evidence.
- 2026-12-30 · Completed 2026-12-30T18:04:11.916657+00:00. The common offline replay verified the source and results against preserved inputs. No operational change.

[Evidence and original files](https://tripofisch.com/sturgeon/lab-notebook/hope216-fields-path-20261230.html#evidence) · [Record](https://tripofisch.com/sturgeon/lab-notebook/records/hope216-fields-path-20261230.json)
