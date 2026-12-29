# Where does connected Bay water differ from one square of averaged depth?

[Sturgeon lab notebook](https://tripofisch.com/sturgeon/lab-notebook/prism-shoreline-20261229.html) · Bay and coastal interfaces · 2026-12-29 · completed

The first western check stopped the tide solve. A larger survey kept 145 split water squares and reached all ten measurement locations.

## Question

Do islands, parallel arms and salt ponds change the connected tidal volume when we keep separate waterways inside a grid square?

## Method

Use the versioned Sturgeon survey, decoded exactly as in the preceding strait study. Project onto a 60 m UTM zone 10N sample grid from the South Bay mudflats through San Pablo and Suisun bays. Use the previous 0.969 m estimate of San Francisco mean sea level relative to NAVD88 as a common approximation. Keep each valid pixel deeper than 0.1 m. Exclude the exterior ocean by terminating the connected grid near the Golden Gate, and end the east passage near Chipps Island. Include Richardson Bay and the northern San Pablo shore to the limit of the available wet bed. Outside water along the Pacific coast must remain disconnected. No added land bridges or artificial channel cutting.

Within each square control volume, label separate four-connected patches before aggregation. A patch has its own surface storage and can communicate across an edge only through a pair of adjacent wet pixels. A passage takes its section from the sum of face widths times the harmonic mean of the two pixel depths. Compare 600 m and 300 m aggregation. Test a 600 m single-patch shortcut, with dry cuts inside a square ignored but no new face crossing, and 600 m with the wet survey restricted to the mapped shoreline. Count surface area and water below the reference plane. Check both against totals on the retained 60 m pixels.

Use exact existing NOAA station metadata to assess support. Report the nearest connected 60 m sample and any dry segment on the mapped straight path. Require a connected sample within 500 m for a gauge estimate. Flag separations above 150 m, water cells missing at the observed point and straight crossings of mapped land. Do not move any station in response to the results. Treat the four current stations separately from tide heights. Check historical imagery and maps first for gross differences in shape.

## Measured

Publish the map, component counts, connected area, volume, uncertainty in the coastal and inland cuts, station checks, terrain hash and script. The two component-preserving resolutions must have identical integrated area and volume to numerical precision. Reject geometry that connects the open Pacific around the mouth, fails to reach Carquinez, or disconnects the inland outlet completely. If a geometry test fails, diagnose and preregister the alternative before modeling observations.

## Results

The first outer edge touched four northern water pixels. Both the survey and its intersection with mapped water showed the same four. We stopped before the tide solve and registered separate extent and inlet alternatives.

The revised 600 m mesh has 4,067 water patches in 3,901 occupied squares. The 300 m version has 14,250 patches. Both retain 1,132.6464 km² of wet surface and 7.2300 km³ below the reference plane.

The survey includes 8.136 km² of connected samples outside the display polygon. Each gauge and current meter lies within 40 m of a retained sample. Alameda's nominal location is dry in the 60 m grid, 34 m from the closest wet sample.

## Physics

Separate four-connected patches prevent an exchange across a dry cut inside a square. The bed, chart datum, wet threshold and observation support still limit the representation.

## Prediction

This check concerns geometric support. Separate forecast tests found no gain from treating a more detailed mesh as a more accurate predictor.

## Decision

Retain the expanded patch method for controlled tests. Leave shoreline and station positions unchanged in the live model.

## Limitations

The depth grid is a diagnostic approximation to a fixed shoreline aligned with local mean sea level. A modern compiled terrain can differ from the bed during any replay. Navigation structures, freshwater discharge, density, wind, waves, flood-dry migration and any subgrid conveyance below the sampling scale are unresolved unless separately registered.

Pairs of 60 m survey samples can miss channels, piers and barriers. Four-connectivity prevents corner-only links. Satellite images supply broad spatial evidence and cannot certify a wet flow path.

Historical measurements can have been revised. First receipt is unverified. No deployment.

## Reproduction

Run quickcheck.py for the compact numerical audit, then use the linked replay guide for the complete computation. The input index distinguishes archived station files, terrain and historical publications.

## Record history

- 2026-12-29 · Registered hypotheses, calendar and acceptance rules before the calculation.
- 2026-12-29 · Retain the expanded patch method for controlled tests. Leave shoreline and station positions unchanged in the live model.

[Evidence and original files](https://tripofisch.com/sturgeon/lab-notebook/prism-shoreline-20261229.html#evidence) · [Record](https://tripofisch.com/sturgeon/lab-notebook/records/prism-shoreline-20261229.json)
