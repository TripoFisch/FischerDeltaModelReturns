# How strongly must station coordinates be trusted before changing a river reference?

[Sturgeon lab notebook](https://tripofisch.com/sturgeon/lab-notebook/river-axis-projection-20261229.html) · River line and bank geometry · 2026-12-29 · completed

Six direct stations retain their displacement direction throughout the coordinate perturbations.

## Question

Bank pins, bridges and release proxies can shift a nearest-segment projection away from a true hydraulic reference. Which placements remain distinct with explicit coordinate perturbations?

## Method

For the complete earlier release and main station panel, perturb each marker on fixed 10, 30 and 100 m rings at 24 bearings. Re-project onto the same channel with the project's nearest-segment function. Report extrema in along-axis distance, clipping at the ends, signs and overlap with registered distances. Compare full projection, a bounded adjustment, and a gate using displacement, transverse distance and longitudinal ambiguity. Analyse deliberate proxy and end-of-axis placements separately. Do not assign a probability to the perturbations.

## Measured

A stable direction across the 100 m ring, a minimum 100 m correction throughout, a direct nonproxy source and no end clipping are required to recommend a reference for independent checking. Coordinate stress is neither a manufacturer tolerance nor field truth.

## Results

The six stable locations are Sacramento 11377100, 11389500 and 11447650, American 11446500, Bear 11424000 and Stanislaus 11303000. The test perturbs each original marker on three rings at 24 bearings.

At Wheatland the largest perturbation ring still projects between 788 and 997 m along the model. Freeport projects about 850 m upstream of its recorded river distance. Vernalis clips at the modeled outlet.

## Physics

An insensitive projection suggests a persistent reference discrepancy. It cannot distinguish an intentionally offset station from a network-distance error.

## Prediction

This is spatial stability under fixed perturbations, without a forecast or probability of error.

## Decision

Prioritize the six references for independent location and transport checks. Preserve the proxy and clipped cases.

## Limitations

Sturgeon 2.1.3 internal research using the earlier 2017–24 field record and the two archived USDA NAIP seasons via CDFW. Inputs have been inspected previously. No new holdout claim. The 2020 image is the only one allowed for fitting a path. The 2022 image is for transfer diagnostics only. Keep all 2025 and other reserved periods closed. Aerial contrast on summer imagery establishes neither flood connectivity nor water depth. Do not move a production gauge or change a live file.

The numerical tests are isolated research only. No production change. Shape comparisons condition on observed discharge and cannot measure an issued forecast. Spatial evidence derives from USDA NAIP via CDFW under Creative Commons Attribution.

## Reproduction

Use an isolated workspace and restore the separately archived 2017–24 survey responses and both USDA NAIP image archives. Follow the offline instructions, then run python -B verify_axis.py all with the separate acquisition cache. Without that cache the source links, results and original public-file checksums remain available.

## Record history

- 2026-12-29 · Registered the comparison before evaluation.
- 2026-12-29 · Completed the registered checks and saved the comparisons and research decision. No operational change.

[Evidence and original files](https://tripofisch.com/sturgeon/lab-notebook/river-axis-projection-20261229.html#evidence) · [Record](https://tripofisch.com/sturgeon/lab-notebook/records/river-axis-projection-20261229.json)
