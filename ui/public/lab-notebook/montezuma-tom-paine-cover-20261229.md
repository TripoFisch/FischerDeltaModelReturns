# Is vegetation uniform along Tom Paine Slough?

[Sturgeon lab notebook](https://tripofisch.com/sturgeon/lab-notebook/montezuma-tom-paine-cover-20261229.html) · Suisun Marsh · 2026-12-29 · completed

Two DWR drone surveys specifically targeted aquatic vegetation, but no image tiles arrived. The survey metadata alone cannot show where plants obstruct the slough.

## Question

Do the same reaches look different in two independent autumn drone surveys?

## Method

Sample center and lateral profiles at fixed distances from the DWR axes. Check three thresholds, missing or dark pixels and consistency between years.

## Measured

Visible green fraction, coverage, between-reach variation and position sensitivity. No gauge score enters this test.

## Results

DWR published survey descriptions for November 22, 2021 and November 9, 2023. The listed ground resolution is approximately 1.4 and 1.5 cm respectively. The imagery covers a flight line along Tom Paine. Neither description identified external ground control.

Both metadata requests succeeded. Six 0.5 m image requests in the DWR channel projection timed out. A second attempt used the service’s native UTM projection and smaller 300 m squares. All four requests also timed out.

No sampled axis or off-axis position had a usable pair. There is no measured green fraction or rank contrast. The zero valid contrasts represent missing coverage.

## Physics

The agency flight descriptions support the existence of relevant photography. They do not establish plant coverage, depth or site resistance.

## Prediction

No model or gauge score was inspected for this comparison.

## Decision

Withhold the drone interpretation. Use independently available agricultural imagery and a separate satellite scene in a new registered study.

## Limitations

RGB imagery can miss submerged plants and confuse banks and water. It cannot establish seasonal roughness in 2026.

## Reproduction

Run tp_cover_fetch.py and tp_cover_native.py to request bounded DWR imagery and record the returned hashes or missing responses. Run tp_cover_scan.py offline to audit coverage. Server availability may change. The receipt summaries retain the two source links and credit Michael Baldwin, P.E., DWR NCRO, without republishing raw tiles.

## Record history

- 2026-12-29 · Registered before inspecting the new numerical results.
- 2026-12-29 · The archived URLs and metadata succeeded, but both image export methods timed out. Preserved the null result and moved the alternate source to a separate question.

[Evidence and original files](https://tripofisch.com/sturgeon/lab-notebook/montezuma-tom-paine-cover-20261229.html#evidence) · [Record](https://tripofisch.com/sturgeon/lab-notebook/records/montezuma-tom-paine-cover-20261229.json)
