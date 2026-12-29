# Do the Indian Slough and Discovery Bay stations agree with the entrance model?

[Sturgeon lab notebook](https://tripofisch.com/sturgeon/lab-notebook/montezuma-discovery-gauges-20261229.html) · Suisun Marsh · 2026-12-29 · completed

Opening both Discovery Bay entrances gave a slightly better level at the Indian Slough proxy but a worse tide inside the bay on all six dates.

## Question

Can separate measured levels distinguish an open marina from a one-way numerical connection?

## Method

Verify two California stage stations independently. Preserve the declared clock and location before comparing amplitudes, timing and levels with the same simulated histories.

## Measured

Position, station and temporal coverage, reference datum and direction of observed versus modeled differences.

## Results

The paired CDEC water-level series supplied 8,031 simultaneous quarter hours across the six windows. We checked the raw JSON and CSV clocks separately, retained valid pairs and found no one-foot jump in either station series. The eastern DBI registry point lies about 478 m from the exterior model node. DBD is inside a residential waterway more than 2.7 km from the western entrance.

With DBI represented by the exterior node and DBD by the pool, mean centered level error was 0.2975 and 0.3208 ft. Their difference had 0.08088 ft error, with a typical 12-minute error in the principal lunar tide timing. The minimum equation left all three quantities within 0.00003 ft of the originals.

Two fully reversible entrances changed the level errors to 0.2962 and 0.3891 ft. Sharing the original return capacity changed them to 0.2948 and 0.3481 ft. Error in the level difference rose to 0.1295 and 0.0992 ft respectively. Both missed the tidal difference timing by a median 27 minutes or more.

Removing the most influential observation or using hourly data retained the harm in the level difference. Interpolating DBI along the eastern route gave 0.1148 ft error for the original level difference. The two alternatives again lost, including after moving the estimated instrument position 50 m either way. Assigning both instruments to one uniform pool erased the simulated difference altogether.

## Physics

The internal waterway response matters more than a small exterior improvement. The observed water-level difference changes with the tide. Two level instruments do not establish western flow direction or pump operation.

## Prediction

The minimum equation passed the paired local checks by only a tiny margin. Neither reversible static alternative passed them. Location uncertainty is much larger than the apparent gain from the numerical repair.

## Decision

Preserve the signed and centered level difference as a local diagnostic, test travel time along the interior waterway and seek independent western evidence.

## Limitations

A level change cannot on its own establish the signed flux or date of a closure.

## Reproduction

Use discovery_sources.py, discovery_photos.py and discovery_fetch.py with the recorded public URLs and hashes. Run discovery_check.py before discovery_gauges.py discovery-main vmin oopen ototal. Warm-up is 172 hours on November 19 and 168 hours otherwise. Inspect the per-case measures, alternative gauge locations and aggregate checks.

## Record history

- 2026-12-29 · Registered before inspecting the new numerical results.
- 2026-12-29 · While checking the six clocks, the original guard for 168 h of warm-up stopped on November 19. Match its 172 h and verify the unchanged first time, final time, step count and all 332 h of common reporting times. No forecast timestamp changed.
- 2026-12-29 · Finished the two-instrument checks on six historical issues. Preserved the alternate placement, clock, hourly and single-reading sensitivity tests.

[Evidence and original files](https://tripofisch.com/sturgeon/lab-notebook/montezuma-discovery-gauges-20261229.html#evidence) · [Record](https://tripofisch.com/sturgeon/lab-notebook/records/montezuma-discovery-gauges-20261229.json)
