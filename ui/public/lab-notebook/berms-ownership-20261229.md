# Which model already carries the bend, the apparent pond and the island channels?

[Sturgeon lab notebook](https://tripofisch.com/sturgeon/lab-notebook/berms-ownership-20261229.html) · Bay and coastal interfaces · 2026-12-29 · completed

A large northern gap already belongs to Delta channels. The southern pond does not.

## Question

Would opening the largest apparently missing channels in the 2021 Bay mesh duplicate the river network, bypass a gate or assign water to the wrong reach?

## Method

Freeze the earlier 2021 SFBOFS mesh after Sturgeon’s mask, coarsening and configured East Bay cut. Keep a second comparison on its connected full-resolution counterpart and the earlier boundary-preserving alternative. Use the archived compiled Delta map lines and independently checked DWR centerlines. Keep network channel IDs distinct from zero-based element numbers. Validate the source geometry against the original hash and the compiled endpoints against the authorized historical input table. No calibration, future water data, or updates to a donor are allowed.

Intersect the two largest connected mapped patches outside the model and the largest opposite patch from the aerial study. Preserve their original area, names and coordinates. Compare network channel and reservoir support, marsh mouths and the independent 60 m Bay pressure grid. Separate crossing lines, represented flow, channel footprints, point proxies and missing bed. Project to UTM zone 10 with the baseline CRS for each source. Never count one piece of surface twice. Keep missing or incompatible source support explicit.

Run the unmodified network-to-mesh handoff on archived geometries. Measure channel length in each patch, assigned ownership, nearest nodes and gate evidence. Keep centerline length separate from area. Use the physical survey only to identify existing storage or depth support. Look for continuation at the northern and southern edges and channel overlap through the island. Check against the prior aerial receipts, including survey year and image date limits.

## Measured

Require patch areas to reproduce within 0.1 m² and no duplicate channel IDs. Confirm every channel cited as a hydraulic route in the input channel list and identify relevant endpoints, cut side, nodes and separate attached control structures when available. A mapped but unrepresented patch needs a documented connection and hydraulic support before a test can add volume.

## Results

Of 553 compiled network elements, 551 match DWR channel identifiers and endpoints. The two model additions remain visible without source verification.

All 14 lines intersecting the northern patch remain with the network there. It includes the Montezuma and Roaring River controls.

The 5.36 km² South Bay patch has no Delta channel inside. The previous grid represented 1,493 centers with bed estimates but no connected path to the adjacent open water and four without bed support.

## Physics

Overlapping display geometry could count a channel twice. Controlled pond exchange requires explicit pathways.

## Prediction

Geometry audit only. No station forecasts or hydraulic volumes rescored.

## Decision

Preserve northern network ownership and investigate the southern control structures separately.

## Limitations

Static line contact cannot validate discharge or the vertical extent of flow. An inferred channel width, a marsh mouth or a disjoint mapped pool is insufficient to turn a whole polygon into connected open water.

A physical model test cannot authorize an operational change. No deployment.

## Reproduction

Run quickcheck.py for the compact numerical audit, then use the linked replay guide for the complete computation. The input index distinguishes historical publications, station files and code identities.

## Record history

- 2026-12-29 · Registered hypotheses, calendar and acceptance rules before the calculation.
- 2026-12-29 · Preserve northern network ownership and investigate the southern control structures separately.

[Evidence and original files](https://tripofisch.com/sturgeon/lab-notebook/berms-ownership-20261229.html#evidence) · [Record](https://tripofisch.com/sturgeon/lab-notebook/records/berms-ownership-20261229.json)
