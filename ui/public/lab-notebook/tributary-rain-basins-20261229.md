# Where does forecast rainfall actually land?

[Sturgeon lab notebook](https://tripofisch.com/sturgeon/lab-notebook/tributary-rain-basins-20261229.html) · Weather and runoff · 2026-12-29 · completed

A single weather cell misses much of the Cottonwood watershed.

## Question

How much of the coarse forecast grid drains past each gauge, and what does a center-point estimate miss?

## Method

Use public NHDPlus NLDI outlet basins and USGS gauge metadata at Clear, Cow, Battle and Cottonwood creeks. Compute overlap in equal-area coordinates with every intersected half-degree forecast cell, retain fractional areas. Compare to a single cell at the mapped centroid. Check station drainage areas and lateral overlaps before evaluating any rainfall model. Distinguish upper-watershed drainage from the ungauged gap at Bend. November 2024 issues on 11, 14, 16, 18, 19, 20, 22 and 25. Challenge issues each Tuesday from January 3 through February 21 of 2023, eight in all. If an archive is unavailable keep its issue as missing. If one or more challenge forecast archives lack HEFS or GEFS, also examine the same January and February day numbers in 2024, separately as further development after locking the tests. Rain messages only on November 11, 18 and 22 and challenge January 3, January 10 and February 21. No late substitution. The fixed limited samples include overlapping storms. None are independent weather realizations.

## Measured

If a basin label cannot be substantiated or differs from station area by more than 5%, leave it out of runoff forecasts and document why. Never treat a regulated drainage as a natural catchment. Do not infer basin soil or snow properties from geometry alone.

## Results

Mapped Cow, Cottonwood, Battle and Clear drainage areas each match USGS station area within 1.1%. The four polygons have no common area. The largest forecast cell covers 82% of Cow, 44% of Cottonwood and 56% of Battle.

About 1,282 km² of the drainage above Bend remains outside the five contributing gauge areas. That difference cannot be assigned to one channel by subtraction alone.

## Physics

The station polygons support area weighting. The roughly 29% ratio of additional drainage to the three modelled tributary areas can limit an extra runoff hypothesis.

## Prediction

Subgrid precipitation is unresolved. Geometry by itself cannot demonstrate a gain over a forecast.

## Decision

Retain the mapped overlap weights and test the centroid as a sensitivity. Keep Clear and Keswick as regulated boundaries in this replay.

## Limitations

Sturgeon 2.1.3, Bend Bridge and the contributing rivers. Exploratory flood forecasting. Nov 2024 is the known failure. Fit only pre-2023 USGS approved daily observations. Reserve Jan-Feb 2023 station comparisons until code freeze. Do not consult 2025 or protected records. The 12 UTC forecast day starts at 08 UTC the following morning, a 20-hour allowance to receive the forecasts. Require source updates before launch. Hold observations to 10 UTC of the nominal issue day or earlier. Archived times cannot prove live receipt or historic observation revisions. No operational changes.

Retrospective analysis. No live forecast, alert, fish indicator or public score changed.

## Reproduction

Restore the earlier receipts and matched archived inputs in an isolated workspace. Follow the offline instructions, then run python -B verify_rain.py all with the separate acquisition cache. Without that cache the source links, results and original public-file checksums remain available.

## Record history

- 2026-12-29 · Registered the comparison before evaluation.
- 2026-12-29 · Completed the registered checks and saved the comparisons and research decision. No operational change.

[Evidence and original files](https://tripofisch.com/sturgeon/lab-notebook/tributary-rain-basins-20261229.html#evidence) · [Record](https://tripofisch.com/sturgeon/lab-notebook/records/tributary-rain-basins-20261229.json)
