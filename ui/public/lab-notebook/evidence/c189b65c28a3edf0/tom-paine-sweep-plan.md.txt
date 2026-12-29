# Can the repeated cross lines bound low-water area without a flat water surface?

December 29, 2026. The registered windows passed at 2 ft but lost
bank support at 3 ft, and the first terrestrial test was withheld for
lack of a stable water plane. Keep both decisions. The two alternatives
below use the entire 1.376 km of DWR 185, neither rescaling geometry
nor adding artificial levee topography. No new water or salt simulation.
Existing gauge, 20%, 50%, 80% and downstream profiles are known.

## First alternative, full length and full width

Use DWR [survey layer 57](https://gis.water.ca.gov/arcgis/rest/services/Elevation/i06_Singlebeam_Bathymetry/FeatureServer/57)
and the same datum checks as in the earlier study. Request every
point within the native 185 bounding box enlarged by 60 m. Order by
OBJECTID, retain all pages and de-duplicate. Clip to 50 m from the
185 centerline and restrict to the interior orthogonal projection.
This excludes points upstream of the original channel. Keep only
200 ft neighborhoods of 185, and only points closer to 185 than any
other Tom Paine segment. Compare the native and reduced axes.

Use all 10 m bands whose centers are 5, 15, 25 m and so on from the
upstream end, with a half-band-offset repeat. At each band project
all observations onto the local normal. Reuse the count, orientation,
gap, minimum span and both-bank rules, requiring eight or more finite
observations, a span at least 10.65 m, an angle no greater than 30°,
a gap no larger than 4 m and observations on both sides. Keep the
0.1 m bin and 0.10 ft uncertainty. Exclude any profile lacking a
unique cross-channel trend or forming a projected turn back across
the axis. Use direct area, top width, perimeter and Manning geometric
factor at 2, 2.2, 3 and 5 ft as before. Match the same source transect
across axes using shared point IDs or chainage within 15 m. Report
unmatched locations and keep interleaved strips distinct. Count
independent cross lines at least 30 m apart selected upstream first.

## Second alternative, explicit high ground

Test the earlier locations and all supported full-length sections
against the surrounding high ground. Use a one-foot native DWR Zone 3
grid where covered. No vertical adjustment of old survey values.
Without interpreting the low terrain as a water level or bed, only
seek outer points above 5 ft NAVD88 by at least 0.3 ft for five
contiguous feet. For each side start from the measured endpoint
and search outward no more than 50 m from the axis. Compare the
center and ±3 ft median, and use the farthest limit under ±2 m
registration. Reject estimates when those two widths disagree by
more than 20%, an apparent crossing blocks the channel, or no
persistent dry land is seen on either bank. Report the maximum missing
area at 3 ft assuming an extension no deeper than the endpoint minimum.
Also allow an unobserved side trough down to the profile bottom in
the extension as a high-risk stress check. Terrain over water never
supplies a sounding.

## Decision limits

For a sensitivity candidate require at least three distinct locations
passing on both axes, at 2 and 3 ft, across both band offsets and all
declared stage, angle and position uncertainty, with archive error
above 10% in a consistent direction. Require at least half the accepted
low-water profiles to have high-stage bounds or measurements, and a
passing location in each third to justify a whole-reach test. Report
whether the bottom-depth stress case reverses the conclusion. Even a
pass cannot authorize field replacement until the hydraulic setup,
time-series measurements, forecasts and independent high-water profiles
are assessed. A failure limits further investigation to localized
sensitivity perturbations or improved surveys.
