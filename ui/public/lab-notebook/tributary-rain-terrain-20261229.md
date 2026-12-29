# What elevation and travel paths do the storm basins contain?

[Sturgeon lab notebook](https://tripofisch.com/sturgeon/lab-notebook/tributary-rain-terrain-20261229.html) · Weather and runoff · 2026-12-29 · completed

Cottonwood is longer and has a slower surveyed high-flow response than Cow or Battle.

## Question

Are these interchangeable watersheds, or do their geometry and measured channel speeds require distinct runoff response times?

## Method

Use bounded USGS 3DEP terrain over the mapped creek watersheds, NHDPlus mainstem paths from each gauge upstream, and historical USGS channel measurements ending 2022. Compare upper and lower relief percentiles and station velocity against longitudinal lengths. Examine how often the three Daymet points sample high or low terrain, and what fraction of winter precipitation appears as likely snow.

## Measured

No scores, no production change. Use only catchments matched within the original 5% area check. Reject an invalid elevation grid or ambiguous measurement units and trace missing or controlled segments. Present geometry as modern support, not historical launch-time observations. Velocity at a single station is an explicit sensitivity, never a measured whole-river response.

## Results

Mapped upstream mainstems span about 72 km for Cow, 101 km for Cottonwood and 72 km for Battle. Historical field records provided 239, 277 and 254 usable flow and velocity pairs respectively.

Measured outlet speed applied to a half-length Manning wave gives estimated times of 5.7, 11.0 and 6.1 hours. Battle’s median terrain elevation is 1,261 m versus 536 m at Cow and 482 m at Cottonwood.

## Physics

This physical contrast supports testing different runoff timing and snow exposure. Outlet speed does not reveal hillslope or subsurface transit.

## Prediction

The measurements motivate a trial. No forecast gain is implied by the mapped geometry.

## Decision

Test the resulting time scales against fixed routing, preserve the map and field assumptions, and make no production change.

## Limitations

Sturgeon 2.1.3, Bend Bridge and the contributing rivers. Exploratory flood forecasting. Nov 2024 is the known failure. Fit only pre-2023 USGS approved daily observations. Reserve Jan-Feb 2023 station comparisons until code freeze. Do not consult 2025 or protected records. The 12 UTC forecast day starts at 08 UTC the following morning, a 20-hour allowance to receive the forecasts. Require source updates before launch. Hold observations to 10 UTC of the nominal issue day or earlier. Archived times cannot prove live receipt or historic observation revisions. No operational changes.

Retrospective analysis. No live forecast, alert, fish indicator or public score changed.

## Reproduction

Restore the earlier receipts and matched archived inputs in an isolated workspace. Follow the offline instructions, then run python -B verify_rain.py all with the separate acquisition cache. Without that cache the source links, results and original public-file checksums remain available.

## Record history

- 2026-12-29 · Registered the comparison before evaluation.
- 2026-12-29 · Completed the registered checks and saved the comparisons and research decision. No operational change.

[Evidence and original files](https://tripofisch.com/sturgeon/lab-notebook/tributary-rain-terrain-20261229.html#evidence) · [Record](https://tripofisch.com/sturgeon/lab-notebook/records/tributary-rain-terrain-20261229.json)
