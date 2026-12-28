# Radar near the Gate: verified coordinates, timing and processing limits

[Sturgeon lab notebook](https://tripofisch.com/sturgeon/lab-notebook/radar-gate-resolution-20261206.html) · Bay and coastal interfaces · 2026-12-06 · completed

A new 500 m observation cohort was admitted only after rejecting shifted NCSS longitude arrays and checking corrected requests against the native grid. Historical source metadata exposes spatial averaging and speed-selection limits; centered time bounds are independently verified. This fixes the research intake, not model currents.

## Question

Can a separately verified 500 m radar product clarify near-Gate validation, and what observation operator and quality limits must the comparison retain?

## Method

Freeze the 500 m source, rectangle, 15-day acquisition and common-mask model comparison before new observation values. Keep the existing 2 km contest and all masks unchanged.

Retain all 15 original NCSS replies and parser failures. Independently obtain native DAP coordinate axes; reject a wrapped coordinate array if it does not identify actual source-grid locations.

Before inspecting 500 m velocities, document one amendment clipping the request to the native domain. Check the original first day, then all remaining fixed days, without moving observations, substituting dates or selecting by current errors.

Retain direct DAP time/depth bounds and retrieve six original hourly source metadata records, three dates for each product, rather than assume current aggregation attributes describe every historical source.

Use an independent offline SciPy NetCDF/ASCII/DAS parser, with no acquisition or production-decoder imports, to reconstruct normalized arrays, check geometry and verify clocks/metadata from raw public replies. Model scores belong to the separate Bay diagnosis.

## Measured

Raw response hashes, coordinate arrays and native-axis residuals; complete hourly clocks, finite-vector counts, exact normalized values and NaN masks.

Time/depth bounds, declared radial/total speed thresholds, site/radial/HDOP requirements and spatial search radii at the retained historical source times.

All failed requests, changed coordinate request bounds, exact executed sources and public-only reproduction identities.

## Results

All 15 initial NCSS chunks fail coordinate identity. Their 39 longitudes begin at 237.350006 degrees; wrapping alone starts near -122.650, outside the native western bound -122.59347 and cannot recover the real grid. None of these velocity arrays is scored.

The documented clipped request yields 360 hourly records from November 20 through December 4, 41 latitudes, 38 longitudes and 55,314 finite vectors. Normalized SHA-256 is 278abc139eaffc00eb8d89989d60503b1f40a951c5926fd26a784a3c3d44093c. Every returned coordinate maps uniquely to the native grid; maximum difference is 6.41114e-6 degrees, below the frozen 1e-5 tolerance.

Every retained aggregation timestamp has centered bounds −1,800/+1,800 seconds: 2,208 2 km and 2,207 500 m records. Declared depth bounds are 0–1 m and 0–0.3 m respectively, with nominal depths 0.55 m and 0.15 m.

Six original source records at November 21 00 UTC, November 28 00 UTC and December 4 23 UTC confirm 100 cm/s radial and total speed settings, HDOP 1.25, at least 2 sites/3 radials and unweighted least-squares combination. Search radii are 3 km for 2 km and 0.75 km for 500 m.

Independent offline reproduction checks 2,813,783 values/contracts, reconstructs all 15 accepted replies exactly against normalized arrays, preserves and rejects all 15 initial coordinate arrays, and verifies all six historical metadata records. The package contains 103 payload files in one download below 8 MB.

## Physics

The accepted observation coordinates and time/depth interpretation are explicit and reproducible. Radar radial selection and spatial averaging can limit fast narrow-channel validation, but their metadata does not establish model truth or explain every missing vector.

## Prediction

This record evaluates observation intake and interpretation only. No model current, dye or forecast improvement is tested or claimed; all paired model comparisons are retained in the separate Bay diagnosis.

## Decision

Use the verified 500 m cohort as an additional diagnostic, preserve the original 2 km contest, and compare physically centered model intervals with clearly disclosed depth differences. Seek exact radial geometry and independent acoustic measurements; do not damp model currents to fit the radar product.

## Limitations

Historical processing parameters were checked at six source records, not every hour. Aggregation metadata may describe its newest source file. No strict cap is imposed on all rounded published vectors.

The two products have different grids, footprints, depth and support; a lower score on one is not a software improvement on identical observations.

Correcting the research request does not change the production adapter or source data. Native-axis mismatch caused rejection, not coordinate repair of the returned measurements.

This is retrospective development evidence. No source-model or radar field is declared ground truth, and no radial-vector reconstruction or current-model score is part of this intake record.

## Reproduction

Verify the public manifest and archive SHA-256/bytes, then extract into an empty directory. With Python, NumPy and SciPy, run python extracted/source/reproduce.py extracted --output reproduction.json.

The archive contains initial failed replies, corrected 15 chunks, normalized arrays, native axes, time/depth bounds, six original source metadata records, all receipts and executed source. It requires no network or original model forcing.

## Record history

- 2026-12-06 · Completed bounded 500 m acquisition with a pre-score coordinate amendment, historical processing-parameter verification and independent public-only decoding. Preserved initial failures and all original contest bytes; no production adapter, current field or default changed.

[Evidence and original files](https://tripofisch.com/sturgeon/lab-notebook/radar-gate-resolution-20261206.html#evidence) · [Record](https://tripofisch.com/sturgeon/lab-notebook/records/radar-gate-resolution-20261206.json)
