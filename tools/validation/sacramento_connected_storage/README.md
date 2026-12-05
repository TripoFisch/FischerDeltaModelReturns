# Sutter connected storage and independent radar extent

**4 December 2026: the missing Sacramento water is still unresolved.** A full-footprint, single-gauge storage assumption almost closes November's budget arithmetically, but the available evidence does not establish that assumption. Independent radar classification covers a much smaller positive-water area; the gauges have different temporal behavior, and the regional storage calculation fails its original-support gate. No residual-derived source, fitted area, production storage correction or forecast improvement was introduced.

## Fixed calculation and actual results

The [plan](plan.json) was frozen before new geometry-dependent calculations, after the previous residuals and point-stage totals were known. The five reused April/November budget masks, upstream BSL control volume, and old mainstem zero/p10/median/p90 tangent-width assumptions are unchanged. Public [DWR bypass polygons](https://catalog.data.gov/dataset/i12-flood-bypasses-2014) give a **77.468510 km²** union in California Albers; independent geodesic area differs by 1.55 m². These are historical display polygons, not current surveyed banks, a connected wet area, or a stage-area curve.

The finite alternatives use fractions 0, 1%, 10%, 25%, 50% and 100% of that footprint, with each fully supported gauge independently supplying its measured stage change. The equation is `ΔS = area × fraction × ΣΔstage`; the remaining upper budget is `previous residual − ΔS`. Missing intervals remain missing. No interpolation over gaps or contraction of the original budget mask is permitted.

The table gives the **conditional** remaining upper residual (m³/s), using the previous median mainstem-width case and SB2 (the only stage complete on all five masks). Negative means an unexplained water input or release remains. These are bookkeeping scenarios, not discharge predictions.

| Reused window | Matched hours | No bypass storage | 10% footprint | 25% | 50% | Entire footprint |
|---|---:|---:|---:|---:|---:|---:|
| April pre-origin | 68.25 | −12.379 | −8.631 | −3.009 | +6.361 | +25.101 |
| April release pulse | 186 | +0.866 | −1.074 | −3.983 | −8.832 | −18.529 |
| April later storm | 123 | −44.404 | −49.256 | −56.535 | −68.667 | −92.930 |
| November full | 303 | −53.930 | −48.648 | −40.725 | −27.521 | −1.111 |
| November transfer | 246 | −57.568 | −51.862 | −43.303 | −29.039 | −0.510 |

Every old-width case and the additional complete SB1/SB3 alternatives are in [full results](evidence/results.json). The pulse and April storm harms must remain visible: storage does not automatically improve the budget. The lower-reach budget is unchanged by every bypass scenario, including its previous mainstem-storage regression; exterior cancellation is retained.

For November transfer, the existing BSL-expanded deficit is **61.588356 Mm³**. Old median mainstem storage reduces it to **50.982071 Mm³**. Applying SB2's summed 0.652272 m fall over the covered intervals to the entire mapped footprint yields **50.530540 Mm³** of hypothetical release. The near-match is not evidence that this was the real source. Using only SB2's independently assigned geographic sector, even its entire **15.725034 km²** footprint would give **10.256999 Mm³**, still conditional on wetness and connectivity.

The nearest-station geographic partition is fixed without looking at the residual: SB1 south **47.592453 km²**, SB2 middle **15.725034 km²**, SB3 north **14.151024 km²**. This is a diagnostic spatial partition, not a hydraulic storage subdivision. **All five regional sums are gated**, because at least one required stage lacks part of the original mask. In the transfer window SB1 lacks 1.5 h and SB3 0.5 h. On the separately disclosed **245.5 h** SB2/SB3 common subset, their cumulative changes differ by **−0.691896 m**, with increment-rate correlation **−0.332**. Constant datum offsets cancel in these temporal differences; missing absolute datum ties still prevent an absolute water-surface or hydraulic-gradient interpretation. These gauges cannot simply be treated as interchangeable level-pool measurements.

## Actual Sutter satellite evidence and an ingestion fix

A separate [satellite plan](satellite-plan.json) selected the whole November 1–December 2 catalogue before examining imagery. The first acquisition stopped at its 48-tile limit when NASA returned 76 records. A recorded [resource-only amendment](satellite-resource-amendment.json) raised the limit to 96; windows and scientific rules stayed fixed. **All 76 granules were acquired**, grouped into **17 acquisition groups** whose tile start times span no more than one hour. No favorable subset was chosen. The earliest acquired group is November 5, the last November 30; there is no invented November 1 observation.

The [official OPERA S1 WTR specification, section 4.1](https://d2pn8kiwq2w21t.cloudfront.net/documents/OPERA_DSWx-S1_Product_Spec_v1.0.0_D-108761_RevA_2024-08-16_.pdf) revealed a real adapter defect: S1 water is class **1 (open)** plus **3 (inundated vegetation)**. The old adapter used 1 plus 2 and discarded 3. The corrected adapter preserves original WTR crops and source hashes, rejects incompatible products, excludes old tiles and old cached summaries, and refetches old binary-only data before reuse. Historical flood mosaics are now rejected until reacquired. No historical published scores were silently rewritten.

On the independently mapped footprint, all acquired images contain only WTR classes 0, 1, 3, 251 and 255; **no class 2 is present**. Positive classified water is **3.5703–8.5590 km²**. Of that, **0.3924–1.4526 km²** is inundated vegetation that the old interpretation would exclude. The UTM raster footprint is 77.4313 km²; its slight projection-area difference from equal-area geometry is reported rather than mixed into the storage calculation. At least **99.7873%** of the footprint receives a nonconflicting 0/1/3 classification in every group; the maximum conflicting overlap area is **0.1647 km²**, excluded from both wet and non-water counts.

The observed positive classification is much smaller than the entire footprint, so it **does not establish the full-footprint inundation assumption**. It also cannot prove the remaining land was dry: class 0 can include land-cover masking, and SAR classification can miss water. These snapshots do not establish water depth, a continuous event history, connections through levees/ditches, or exchange with the river. The reported half-pixel-diagonal area bands describe **raster-boundary sensitivity only**, not classification accuracy. They are not uncertainty intervals for total flooding or storage. All groups, original classes, conflicts and geometry support are retained in [satellite results](evidence/satellite-area.json).

## Physical and predictive decisions

Keep the corrected satellite ingestion as a factual data-semantic fix. It materially recovers observed inundated vegetation, but this experiment does not demonstrate a forecast-score gain. Do not add the convenient 50.53 Mm³ release to the river model. A defensible connected-storage term still needs surveyed stage-area geometry and datum ties, gate/drain/return histories, and event-aligned extent that distinguishes disconnected managed flooding from river-connected water. The previous unavailable canal histories and unknown lateral flows remain explicit. Upstream reservoir releases already present in measured boundary flows are not added again, and BSL is not treated as an instantaneous Sutter outlet.

## Execution and reproduction

The storage run used **0.387 CPU s / 74.9 MB peak**; satellite area analysis **0.732 CPU s / 75.9 MB** on the compute server. Acquisition used **5.277 CPU s / 80.5 MB** and about 133 s wall time on the normal runner, reading credentials only through the existing adapter. Each job was capped at one CPU, 1.5 GiB RAM, zero swap, with a 10-minute compute or 15-minute acquisition timeout. Research worker coordination belonged to the parent; GEFS remained active. A Shapely deprecation warning was retained and did not change calculations. Initial local test setup lacked a writable default temporary directory; all **21 focused tests** passed after explicitly selecting the workspace test directory. Targeted Ruff checks passed. Both implementation and scientific interpretation received a separate agent review. A final replay extracted only the public evidence archives into a fresh local directory and reproduced all 17 satellite-group dictionaries exactly; 1,238 packaging/result checks passed, with cross-platform storage differences checked at relative tolerance 1e-10 and absolute tolerance 1e-6. This is reproducibility verification, not another independent scientific event.

Exact input/source hashes, all gains and harms, failed acquisition gate, resource amendment, raw public rasters and runtime receipts are in [the manifest](evidence/manifest.json). Every public asset is below 8 MB. The original archives remain on the compute server and runner. No credentials are in the evidence.

With repository Python dependencies plus Shapely and pyproj installed:

```sh
python tools/validation/sacramento_connected_storage/run.py \
  --attribution ORIGINAL_ATTRIBUTION_JSON --observations ORIGINAL_CDEC_CACHE \
  --geometry EXTRACTED_GEOMETRY_FOLDER --output FRESH_STORAGE_OUTPUT
python tools/validation/sacramento_connected_storage/satellite_area.py \
  --cache EXTRACTED_SATELLITE_CACHE --catalogue EXTRACTED_RETRIEVAL/catalogue.json \
  --geometry EXTRACTED_GEOMETRY_FOLDER/sutter_polygons.json --output FRESH_AREA_OUTPUT
pytest python/tests/test_sacramento_connected_storage.py python/tests/test_opera_migration.py python/tests/test_water_extent.py
```

Frozen source archives preserve the exact source bytes used for both calculations; do not confuse later cache-error handling with an intervention in the already acquired imagery. This is a reused-event physical diagnosis and ingestion correction, not independent validation, a closed Sacramento budget, or a probabilistic forecast.
