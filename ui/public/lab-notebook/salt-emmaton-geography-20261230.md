# Where do the Sherman Island and Emmaton instruments actually sample?

[Sturgeon lab notebook](https://tripofisch.com/sturgeon/lab-notebook/salt-emmaton-geography-20261230.html) · Whole-system quality assessment · 2026-12-30 · completed

The station coordinates support keeping Sherman Island on 434 and Emmaton on 495. Emmaton samples near the bank where two hydraulic branches meet. The long timing error cannot be explained by a large along-channel position mismatch.

## Question

Can the large change of timing between Sherman Island and Emmaton be explained by a mismatch in position, a side channel or a distinct sampled bank?

## Method

Use anonymous CDEC station metadata for SSI, EMM and CSE. Preserve instrument identity, station coordinates, cited time basis and sensor support if available. Compare with the fixed sampling fractions, the oriented hydraulic network and previous same-code map anchors. Register the original points before deriving alternative projections. Use public hydrography or existing shoreline geometry as an independent check. Do not request time series, other dates, protected inputs or reinterpret a missing code.

For each station compare distance to the registered centerline, nearest open mapped support, closest hydraulic axis and signed displacement along the registered line. Treat the direct and any alternative routes as geometric evidence only. Inspect the local section, contributing branches and bank width at each station. Bound the implied velocity if the observed semidiurnal lag between stations represented a translating salt front. Compare the two clock methods and retain sign disagreements. Do not use the strongest lag to choose a position or retune a reach.

If a point lies on a different water body or moves appreciably along a channel, freeze alternatives for a separate physical test. Otherwise investigate storage or transverse mixing. No authority for a location change follows from a single map or phase error.

## Measured

Coordinate mismatches, centerline and shoreline positions, separate station and reach evidence, characteristic translation scale.

## Results

The CDEC event conductivity cards cover all three stations. Sherman Island and Collinsville use a DWR data exchange, while Emmaton uses satellite delivery. None specified an explicit time zone in the checked station fields. These differences alone do not establish any clock error.

All three points lie inside mapped water and their assigned axes are the nearest modeled lines. Sherman Island projected 18.9 m from its registered position along 434, Emmaton within one metre on 495 and Collinsville 22.8 m along 436. Reprojection shortens the Sherman Island to Emmaton path from 2,594 to 2,575 m, less than 1%.

Sherman Island is about 160 m from the nearest mapped bank on a 916 m transect. Emmaton is about 26 m from the bank on a 1,362 m transect crossing the wider confluence. The 294 m width of 495 represents only one branch. At Collinsville the cross section ran beyond the transect and no complete width is reported.

On five stable later windows the 60 to 109 minute lag from Sherman Island to Emmaton implies a translation scale of 0.40 to 0.72 m/s. The independent increment delays also had the same sign. That sign agreement fails on the Collinsville to Sherman Island comparison. Turning the latter timing into a velocity would be misleading.

## Physics

A sensor near the side of a junction can measure different water from the centerline average. The station cards cannot establish an intake position, a cross-channel profile or a path for the salt.

## Prediction

The coordinate check is independent of the error calculation. It establishes no forecast gain or direct current measurement.

## Decision

Retain registered positions and widths. Investigate whether the partition between channels 433 and 495 and transverse mixing near their junction explain a delayed pulse before considering an exchange law.

## Limitations

A station card can refer to a shore facility instead of a sensor intake. A salt peak is not a tidal height crest. Map lines cannot identify submerged gates or confirm a current speed.

## Reproduction

Use the frozen metadata, public shoreline and original geometry with the included guide. Two runs reproduced the position checks, lag scales and vector map. Nine geometry and timing tests passed.

## Record history

- 2026-12-30 · Recorded controls, acceptance criteria and exclusions before inspecting the new test results.
- 2026-12-30 · The initial whole-map intersection failed because individually valid water polygons overlap. Used the local union of all relevant components and left the source intact.

[Evidence and original files](https://tripofisch.com/sturgeon/lab-notebook/salt-emmaton-geography-20261230.html#evidence) · [Record](https://tripofisch.com/sturgeon/lab-notebook/records/salt-emmaton-geography-20261230.json)
