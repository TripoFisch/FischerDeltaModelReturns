# Does Freeport have an independent flow gauge for checking our forecasts?

[Sturgeon lab notebook](https://tripofisch.com/sturgeon/lab-notebook/freeport-metadata-20261231.html) · Forecast scoring · 2026-12-31 · completed

The boundary input, CDEC verification and CNRFC gauge reference all trace to one Freeport station family. Observations at later times can still test a forecast if the earlier inputs and prediction are preserved independently.

## Question

Does the Sacramento boundary forecast use the same point, sensor and flow average as the Freeport verification series?

## Method

Check the California station page against its original hash. Compare the USGS parameter inventory, agency station cross-reference, CNRFC forecast point and the archived regional input rule. Trace which flow average and time convention each code path uses.

Project the catalog coordinates independently along the five directed channels from the Sacramento input to the native Freeport reach. Report map, hydraulic and direct offsets separately. Keep horizontal and vertical datum uncertainties explicit.

Do not download any new measurements, score new starts, adjust the clocks or infer a received forecast from a current web page.

## Measured

Station identities, operator and parameter relationships, projected distances, filter widths, sample cadence, datum limits and availability of issue receipts.

## Results

California identifies the USGS operator and an API exchange for FPT event discharge 20. USGS identifies this station as 11447650. The forecast point FPOC1 also links to that station. These sources do not establish a second independent meter.

The USGS discharge parameter is 00060. Its separately published tidally filtered parameter 72137 is not the selected boundary series. The regional configuration requests a 25-hour average and hourly upstream forecast input. CDEC event readings enter the evaluation without that model-side filter.

The two station catalogs differ by 125 m in plan but project to nearly the same reach position. The CDEC and USGS projections sit 11 and 32 m downstream of the stated calibration point in hydraulic distance. Both are upstream of the midpoint by 134 and 112 m. Their lateral offsets from the axis differ by about 123 m.

The model source is node 330 near Sacramento. The gauge projections are 22.47 and 22.50 km downstream by model lengths. Following the mapped bends gives 22.54 and 22.57 km, compared with about 15.5 km directly. The older 19 km descriptive comment in the archived region file does not reproduce this channel path.

## Physics

Averaging a tidally affected flow measured downstream, then routing that amount back through the reach from upstream, can change the timing and amplitude seen at the meter. Coordinates alone do not determine the effective sampling cross section or hydraulic lag.

## Prediction

The common operator identifies correlated data sources. It does not prove use of observations dated after forecast issuance. Without the exact forecast receipt, raw input vintage and revision history, retrospective accuracy must remain separate from genuine forward skill.

## Decision

Count Freeport once. Retain the original station scores and their distinct issue and target clocks. Keep instantaneous and tidal-average products separate and require an independent downstream check of propagation.

## Limitations

No as-issued coverage is established. CDEC does not establish the underlying integration window or whether exchange revisions always match USGS.

The forecast point has coarse coordinates. Catalog sites, axis projection and historical instrument descriptions cannot supply the modern survey, absolute vertical tie or current meter uncertainty.

## Reproduction

Run free_location.py on the hash-verified station page, input configuration and grid as documented in evidence.md. Compare the frozen catalog extract and the code versions in code.json.

## Record history

- 2026-12-31 · Registered the protocol before opening new results.
- 2026-12-31 · Count Freeport once. Retain the original station scores and their distinct issue and target clocks. Keep instantaneous and tidal-average products separate and require an independent downstream check of propagation.

[Evidence and original files](https://tripofisch.com/sturgeon/lab-notebook/freeport-metadata-20261231.html#evidence) · [Record](https://tripofisch.com/sturgeon/lab-notebook/records/freeport-metadata-20261231.json)
