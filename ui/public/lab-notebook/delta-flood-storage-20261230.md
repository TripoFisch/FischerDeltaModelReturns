# Can a conservative drainage model use the other winters' map?

[Sturgeon lab notebook](https://tripofisch.com/sturgeon/lab-notebook/delta-flood-storage-20261230.html) · Bay-Delta water pathways · 2026-12-30 · completed

Conservative drainage changed the hydrograph but left every primary mapped area unchanged. The few measured images could not distinguish the main Manning response from direct discharge.

## Question

Does finite emptying through a floodway improve area and placement compared to an instantaneous rating or a retained high-water index?

## Method

Withhold all target-year photos and all Landsat 7 observations from model fitting. Route the upstream series through uncalibrated storage and apply the same rating and spatial comparisons as before.

## Measured

Close the daily ledgers and compare total area, mistakes, alternative labels and retained maps. Estimate physical scale separately from proxy skill.

## Results

The storage scenario gave a 2.004-day reference timescale. Across 328 measured days and 12 routing setups, the largest absolute run residual was below 0.00024 m³ and the largest daily residual below 0.000022 m³.

The main Manning reservoir, its half-step check, its 11 am sample and yesterday's flow produced the same six mapped areas as direct discharge. The rating was often pinned at an endpoint. The shared 4.28-point area error and 7.80% spatial disagreement do not establish equal hydraulic performance.

The main linear response worsened area error to 4.73 points and placement to 8.02%. It helped on the single 2011 date but regressed across 2006. Tripling the response scale raised linear placement error to 10.79% and Manning to 8.20%.

## Physics

The outlet laws conserved volume in the numerical check. The observed area response saturated before the candidate flows could separate.

## Prediction

Historical floodway diagnostic only. No operational or forecast score changed.

## Decision

No storage law advances. Seek more intermediate-flow measurements paired with both water area and stage.

## Limitations

The broad rectangular floodway and roughness are illustrative. The gauge measures throughput rather than a surveyed upstream input to a known storage volume.

All scenarios reset at gaps. A daily mean cannot resolve the actual inflow timing within the day. Sparse images limit calibration of the area response.

## Reproduction

Follow README.md in tools/validation/delta_flood_drainage_20261230. Fetch the station and image windows, then run verify.py offline. The complete acquisition cache remains outside the repository. The numerical replay matched all eight result files.

## Record history

- 2026-12-30 · Registered after the independent image test and before computing storage, routed hydrographs or timing comparisons.
- 2026-12-30 · Completed the registered study and repeated the shared diagnostics offline. All 1,531 count checks passed. No operating assumptions changed.

[Evidence and original files](https://tripofisch.com/sturgeon/lab-notebook/delta-flood-storage-20261230.html#evidence) · [Record](https://tripofisch.com/sturgeon/lab-notebook/records/delta-flood-storage-20261230.json)
