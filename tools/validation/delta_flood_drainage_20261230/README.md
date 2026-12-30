# Does the Yolo Bypass flood boundary repeat?

A different camera found a similar spatial pattern. At the same estimated
total area, disagreement with Landsat 7 fell from 14.90% using ground
height to 7.80% using earlier-studied Landsat 5 imagery from other winters.
This is evidence about placement in the Woodland window. It does not
measure 14-day skill, support a specific pump rate or authorize a new
hydraulic connection.

## Evidence

* [Instrument transfer](drainage.md) includes [receipts](sources.json),
  [per-date counts](transfer.json) and [scores](metrics.json). Of 18 target
  scenes, eight passed the primary clarity requirement and six had measured
  flow. Five of the six are from 2006. At the second visibility threshold
  five remain. USGS 11453000 measures total bypass flow. The configured
  anchor differs from the current station coordinates by about 29 m.
* [Survey check](groundsurvey.md) and [results](survey.json) show why
  improving grid resolution alone fails. The [USGS source metadata](https://prd-tnm.s3.amazonaws.com/StagedProducts/Elevation/1m/Projects/CA_NoCAL_Wildfires_B5a_2018/metadata/USGS_1m_x61y429_CA_NoCAL_Wildfires_B5a_2018.xml)
  describe a hydro-flattened surface, collected between August 2018 and
  March 2019. Across 2,790,900 one-metre samples beneath the 3.89 m
  plateau, every sample also rounds to 3.89 m. Registration transforms
  EPSG 32610 to 26910 and rounds the top left to the nearest metre. Height
  is in NAVD88 metres. No bathymetry or point cloud was inferred. The
  initial catalog request for point data timed out. The retry returned
  fourteen tile records. No full tiles were fetched.
* [Storage](storage.md), [routing budgets](budgets.json) and
  [scores](storage.json) test finite response as a separate hypothesis.
  A scenario of 23.4 km length, 2 km width, slope 0.00011 and Manning
  coefficient 0.04 sets a reference travel scale near two days. The
  dimensions and friction are illustrative. The regional slope itself
  is weakly known. The rating clips at the ends of its observed range.
  It therefore maps quite different discharges to identical footprints.
* [Connectivity](topology.md) and [counts](positions.json) test requiring a
  path to the upstream half-edge. Additional [pool controls](pockets.md)
  and [results](pools.json) separate diagonal contact from local standing
  water. A photograph sees water even when a submerged drain, vegetation,
  levee or earlier flood pulse obscures how it got there.

## Shared methods and interpretation

Use the prior study in tools/validation/delta_flood_lift_20261230. The
station daily means are approved 00060, converted by multiplying cubic
feet per second by 0.028316846592. No discharge fill. The estimated area
takes the value of a nondecreasing interpolation on clear Landsat 5
photographs in different winters. For 2006 some information is from 2011.
The prior-only control applies only to position. Discharge and imagery are
retrospective, and a daily mean cannot resolve within-day timing. No date
in these tests is a sealed hydrologic benchmark. The previous camera study
already used these years. This is an instrument check on open seasons.

The [public catalog](https://planetarycomputer.microsoft.com/dataset/landsat-c2-l2)
provided Landsat 7 imagery at the anchor in January through May of 2006
and 2011. Use native grid alignment at 30 m. In a 100 by 66 window reject
QA_PIXEL bits 0, 1, 3, 4 or 5. Water is bit 7. Reflectance tests require
zero QA_RADSAT and nonzero samples scaled by 0.0000275 minus 0.2. Compare
green with near infrared and separately shortwave infrared, requiring both
sums above 0.0001. They share an instrument. Scan gaps, cloud shadow and
wet vegetation can bias the result. No pixels were imputed.

The 65 and 80 groups denote the minimum visible percentage. Control
scores in metrics and storage are equal-date means of absolute area error,
pixel disagreement and signed area bias in percentage points. Per-date
pairs give false wet and missed wet counts. Paired controls use the shared
pixels of the last prior clear picture in the same season. The all group
uses the water flag. Flag, nir and swir share spectral support. Storage
uses q0 for direct discharge and q1, q3 and q7 for declining maxima.
The linear and Manning reservoirs solve the implicit outlet equation by
direct substitution or monotone bisection. Each day, average the storage
by trapezoidal quadrature and convert to an equilibrium discharge.
The 11 suffix uses a nominal 11 am sample with constant daily input.

Position and pool records append the disconnected count and how many
of those pixels were flagged wet, before any contacts outside the sampled
rectangle. All location scores use equal-date disagreement percentages.
The south control tests connection to the south edge. The pool counts
report loss of contact with the northern inlet under ordinary four-way
connectivity, even when diagonal paths are explicitly admitted. Neither
an open rank nor a connected fill represents a hydraulic solution.

## Reproduction

Use Python, NumPy, SciPy, rasterio and pyproj. Rebuild or retain the earlier
Landsat 5 study cache. Set PRIOR to that absolute folder. CACHE and OUT must
be distinct empty absolute folders outside the repository. From here, use
the earlier scripts on the import path. The first four scripts contact
only public observation sources. The verifier works offline.

```sh
export PYTHONPATH="../delta_flood_lift_20261230:$PYTHONPATH"
python acquire.py "$PRIOR" "$CACHE"
python catalog.py "$CACHE"
python metadata.py "$CACHE"
python elevations.py "$CACHE"
python verify.py "$PRIOR" "$CACHE" "$OUT"
```

Reproduction of the [checks](verified.json) requires original responses.
Public metadata or source revisions can change hashes. Private window
caches and temporary signatures stay out of the repository. No production
code or calibration was changed.
