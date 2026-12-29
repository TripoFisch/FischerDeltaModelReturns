# Surface-water support at the survey sites

The earlier [station identity audit](../bay_survey_identity_20261229/README.md) identified six stations with simultaneous named channels, a large error at Wheatland and an exceptional Stanislaus survey offset. The 2020 and 2022 scenes cover all eight sites plus the neighboring Newman station. They were requested from the California Department of Fish and Wildlife's year-specific, four-band NAIP services. The service responses and flight information were inventoried before the geometric comparisons. All earlier field dates remain development evidence.

## Geometry

The marker is the original USGS point on the field survey. The registered gauge position uses the project's existing river chain and centreline interpolator. The routed extent and the last drawable vertex are separate. Positions below the first vertex are identified because the existing function can extrapolate from its first segment. A separate nearest-segment projection is diagnostic only. The marker can be on the bank or bridge. None of the two projections or the marker gives a measured cross section.

For each available axis examine points at 10 m intervals up to 400 m upstream and downstream, clipped to the routed and drawable lengths. Test the originally registered point and separately the diagnostic projected point. Apply signed survey offsets from each origin without rotating the offset toward a wet pixel. Report missing directions, unsupported tributary axes and off-extent or out-of-frame points separately. Count crossings of fixed registered gauges, tributary positions and routed joins. One or more branch arms may be missing from the modeled river axis.

## Water evidence

Use year-specific RGB and near-infrared orthophotos. Use the normalized green minus near-infrared contrast on the distributed unsigned byte values. Compare strict thresholds of −0.10, 0 and +0.10 with connected components of at least 100 square metres using eight neighbors. Exclude pixels that are black or white in every band. Require at least 90% valid coverage and all bands to have standard deviation over one count. The zero threshold is the main diagnostic. These are image contrasts on uncalibrated display values. They are neither a calibrated reflectance nor a direct measure of depth, current or total wet width.

Calculate distance to the nearest retained pixel center in the UTM zone 10N output grid. The graphic display may use smaller pixels on screen and does not enter any computation. Report counts within 5, 15 and 30 m. Water near the edge can extend outside the cutout. Small isolated pools, dark roofs, bridges, vegetation and shadows require visual review. The images are neither contemporaneous with the field measurements nor a validation of flood flow, gauge hardware or forecast skill. Every site and adverse case stays in the evidence.
