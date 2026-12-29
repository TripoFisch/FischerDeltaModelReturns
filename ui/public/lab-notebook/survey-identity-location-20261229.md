# Does the map point identify the measured section?

[Sturgeon lab notebook](https://tripofisch.com/sturgeon/lab-notebook/survey-identity-location-20261229.html) · Field survey identity · 2026-12-29 · completed

All 30 reporting stations have fixed map pins but changing survey offsets.

## Question

A station reference may be geographically precise but crews can survey different sections at different flows. Can field metadata establish how frequently the measured cross section changes?

## Method

Compare point-coordinate uniqueness and distance against signed along-stream offsets, using a geodesic approximation only for separation, never to invent a bearing. Preserve nonunique and unresolved directions. Count methods, locations and changes within a station. For the active river chain compare the largest known offsets with the nearest registered gauge gap. Distinguish a measurement path from a fixed station marker and avoid publishing coordinates for unsupported locations.

## Measured

Require directional, stable metadata and mapped profile evidence before claiming a single observation describes the same hydraulic section. Sensitivity by distance alone cannot identify a bad gauge.

## Results

Of 1,627 consecutive observations at distinct times with signed offsets, 253 shift over 100 m and 212 cross the station marker.

Newman includes an upstream offset of 1,219 m against a registered gauge interval of 382 m. Wheatland spans 457 m. A Stanislaus record reports a downstream offset of 79,248 m.

## Physics

The station marker is not a measured section bearing. A crew's offset can be larger than the modeled gap to another gauge. Large values need independent checks.

## Prediction

The metadata are retrospective evidence about representativeness. No location has been reassigned.

## Decision

Inspect dated imagery for the separate suspect locations and preserve all ambiguous offsets. Require additional sources before moving profiles.

## Limitations

Sturgeon 2.1.3 research using the existing 2017–24 field-channel archive only. All of these dates were already used in prior channel-shape experiments. They are development and diagnostic evidence, even with a chronological fit. No new requests, 2025 rows, protected evaluations, production edits or forecast claims. The field visit time is separate from archive revision or publication time. Later location or channel metadata may describe an outcome but must not enter a predictive estimate.

The numerical tests are isolated research only. No production change. Shape comparisons condition on observed discharge and cannot measure an issued forecast.

## Reproduction

Use an isolated workspace and restore the separately archived 2017–24 survey responses. Follow the offline instructions, then run python -B verify_identity.py all with the separate acquisition cache. Without that cache the source links, results and original public-file checksums remain available.

## Record history

- 2026-12-29 · Registered the comparison before evaluation.
- 2026-12-29 · Completed the registered checks and saved the comparisons and research decision. No operational change.

[Evidence and original files](https://tripofisch.com/sturgeon/lab-notebook/survey-identity-location-20261229.html#evidence) · [Record](https://tripofisch.com/sturgeon/lab-notebook/records/survey-identity-location-20261229.json)
