# Does an independent ground survey recover the flattened Yolo floodway?

[Sturgeon lab notebook](https://tripofisch.com/sturgeon/lab-notebook/delta-flood-groundsurvey-20261230.html) · Bay-Delta water pathways · 2026-12-30 · completed

A USGS one-metre surface reproduces the same artificial plateau over the Yolo Bypass. Increasing grid resolution cannot recover submerged relief here.

## Question

Can modern bare-earth elevations or source point returns distinguish the floodway relief erased by the regional raster?

## Method

Query source catalogs near USGS 11453000. Preserve provenance, avoid broad point-cloud downloads and use georeferenced ground samples only where survey support is documented.

## Measured

Check coverage, identifiers, dates, missing ground and clearance over the plateau. Compare to Landsat 7 at matched area only after source checks.

## Results

The catalog returned one bare-earth tile and fourteen point-cloud records. Only the small elevation window and public metadata were retrieved. A timed-out query for point-cloud metadata succeeded on retry.

The USGS source is marked Hydro-Flattened. Its survey window ran from August 2018 to March 2019. Heights are NAVD88 metres. Of 5,940,000 registered metre samples, 3,068,169 matched 3.89 m to centimetre precision.

All 2,790,900 one-metre samples underlying the earlier 3,101 level cells were also at 3.89 m. The source failed the non-water relief check, so no new wetting order was scored.

## Physics

The catalog documents why the observed plateau is a mapping limitation. No additional bed capacity can be inferred from its flatness.

## Prediction

Historical floodway diagnostic only. No operational or forecast score changed.

## Decision

Reject an automatic upgrade to the finer grid for this plateau. Seek a dry-period survey, independent terrain or bathymetry before adjusting physical storage.

## Limitations

A bare-earth designation does not mean bathymetry. A water surface can have a constant nominal elevation by construction. The survey follows each historical winter.

The two products may share lineage. The point archive availability does not establish a usable measurement of submerged ground.

## Reproduction

Follow README.md in tools/validation/delta_flood_drainage_20261230. Fetch the station and image windows, then run verify.py offline. The complete acquisition cache remains outside the repository. The numerical replay matched all eight result files.

## Record history

- 2026-12-30 · Registered with regional ground known to be level over large portions. No higher resolution local survey data or coverage had been inspected.
- 2026-12-30 · Completed the registered study and repeated the shared diagnostics offline. All 1,531 count checks passed. No operating assumptions changed.

[Evidence and original files](https://tripofisch.com/sturgeon/lab-notebook/delta-flood-groundsurvey-20261230.html#evidence) · [Record](https://tripofisch.com/sturgeon/lab-notebook/records/delta-flood-groundsurvey-20261230.json)
