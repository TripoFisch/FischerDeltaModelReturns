# Reading the Green–Duwamish field experiment

[Hugo B. Fischer's Caltech dissertation](https://thesis.caltech.edu/9180/) is the primary source, [DOI 10.7907/8D5C-BV11](https://doi.org/10.7907/8D5C-BV11). Compare [USGS Professional Paper 582-A](https://doi.org/10.3133/pp582A), particularly [the release and sections](https://pubs.usgs.gov/pp/0582a/report.pdf#page=12), [Renton timing and dispersion](https://pubs.usgs.gov/pp/0582a/report.pdf#page=18) and [point sampling](https://pubs.usgs.gov/pp/0582a/report.pdf#page=24). These accounts concern the same 1965 measurements. The observations were collected during the events. This comparison uses information unavailable at the time of injection.

All page references below count from one in the [54,287,375-byte Caltech PDF](https://thesis.caltech.edu/9180/01/Fischer_hb_1966.pdf). Its SHA-256 digest is `4dec7699714c8474f955361c1c07ff7031ea9982bd46f3bb54da3b8252424844`. See [source ledger and coordinates](geometry.json), [transcribed points](gd_source.py) and [replay instructions](reproduce.md). The release clock, reach length and earlier Sturgeon C120, C131 and C139 assumptions are compared in the [field evidence](../bay_fischer_lab_20261229/field.md).

## Dates, distance and instruments

Table 29 on p. 161 places each site in feet upstream of the mouth. The model coordinate starts at Renton Junction, increasing downstream by 0.3048 m per foot of station difference. The drawn width and the measured longitudinal distance play separate roles. In particular, East Marginal is station 41,450 ft and Cherry is 53,640 ft. The 11,376 ft from Orillia to Renton lies upstream of this transport test.

|Code|Site|From Renton, m|Dye dates|August survey|
|---|---|---:|---|---|
|R|Renton Junction|0|Both, input|Noon|
|L|Skiff 1|1,622|September|No|
|F|Foster Golf|3,057|Both|High and low|
|S|Skiff 2|3,850|September|No|
|C|Cherry Street|4,764|Both|High and low|
|I|Freeway Bridge|5,666|September|No|
|A|42nd Street|7,020|Both|High and low|
|J|119th Street|7,721|September|No|
|M|East Marginal Way|8,480|Both|High and low|
|B|Boeing Bridge|10,653|August|No|

On August 3 at 09:30 and September 9 at 04:30 an upstream team introduced Rhodamine B at Orillia. The two upstream injection points carried equal amounts. We use **measured Renton dye** as input, avoiding the assumption of a fully mixed cloud at Orillia. Relative upstream concentration weights define a mass pulse with unit integral under the mean-flow approximation. A sensitivity weights by positive local speed. The upstream history at Renton already contains the effects of bends and obstacles above the first bridge. All times use the printed local clock. August 4 hours count from 24. No timezone conversion is inferred.

Page 165 describes typical ten-minute bottle samples and more widely spaced tails. Each sample took roughly twenty seconds, about one foot below the surface. Velocity came from Price meters. A point near the surface need not equal a section or depth mean. The one or two velocity profiles at a section have different support from a bottle. The August measurements at 42nd and Boeing are retained despite changes of fluorometer scale and delay in processing standards described on p. 176. The recording instrument at East Marginal provided a separate continuous trace. The September rise there is barely resolved. A late concentration may reflect adsorption and return or trapped water (pp. 162, 179).

## Reading the scan

Use `fc_inspect.preview` from the calibration study. The 2.0 scale render of pages 177–178 uses crop (0.035, 0.035, 0.977, 0.966), fractions from the top left. Figures 55 and 56 use 32.25 and 25.35 pixels per hour respectively. Small offsets by section compensate for the scan tilt. Long dashes represent velocity, short dashes represent stage or depth, and the upper edge of shading gives dye concentration. Convert a vertical displacement of 30.2 or 23.65 pixels to 1 ft/s or 5 ft of stage. Each concentration axis has its own vertical scale. Use relative readings only. Some traces have no explicit location for the final zero. Treat adjacent intervals as linear and estimate peak times to approximately ten minutes. Neither digitization nor repeated interpolation adds independent measurements. A two to three pixel reading discrepancy moves stage by approximately 0.3–0.6 ft and velocity by 0.02–0.04 m/s.

Figure 49 on p. 164 uses scale 3.1 and crop (0.05, 0.05, 0.95, 0.965). Horizontal and vertical scales are 40 ft per 109 pixels and 8 ft per 113 pixels. Trace each surveyed section into a piecewise linear bed and integrate submerged pieces including cut cells on both sides. All sections face downstream. The end coordinates at high stage are the lateral limits of the reconstruction. The width outside that span is unknown.

## Benchmarks against the tide and velocity measurements

At Foster, Cherry, 42nd and East Marginal anchor the minimum observed short-dash reading in each study window to the August low-water survey. The shift from that minimum follows the measured scale. Depth and stage can use different zeros, so this procedure avoids applying a common arbitrary datum. It assumes a similar low-water level on the two dates. September has a larger reported tidal range and this assumption is particularly uncertain then. At Renton use the August noon reading and the brief September average. Use the changing September level at 42nd for East Marginal when a full cycle is missing. Hold levels at the nearest endpoint outside each record. Smooth the level with monotone interpolation averaged over plus or minus 30 minutes. A falling limb can change course much faster than this approximation.

The section approach in [the velocity module](gd_flow.py) computes a symmetric local slope and roughness sensitivity. At fixed slope and roughness a wide-strip approximation makes local speed proportional to depth raised to the two-thirds power. Divide its area-weighted mean by the arithmetic mean at the recorded velocity positions. Multiply the signed point reading by the ratio. Sample positions apply to September. Applying them in August is a sensitivity. The August 31 velocity section in [the strip investigation](../bay_fischer_lab_20261229/field.md) gives another way to assess the placement effect under similar flow. Compare one-half and two-thirds powers, flat speed, fast meters only, and simultaneous shifts of 3% of wetted-survey span. This does not model a bend's transverse pressure gradient.

Interpolate the current in time at each meter and hold the first or last available speed for gaps outside support. For Boeing before its first speed, extend East Marginal. Interpolate between sites along the river. A common-current control applies the Cherry reading everywhere. The steady case uses 0.949 ft/s and the downstream-only case clips reverse motion. These closures conserve tracer but need not satisfy the water balance. Their dye levels are normalized proxies. Independently infer section flows by subtracting the rate of change of surveyed volume upstream from constant Renton inflow, starting at 310 cubic feet per second in August. In September scale 310 by Auburn's 235/266 ratio. Neither inflow accounts for short-term tidal storage upstream of Renton. End the volume integral at East Marginal and extend flow and area past the last section. The method makes no claim of local continuity in that extension. Meter support, lateral incompleteness, absent intermediate sections and gaps in the stage traces all constrain interpretation.
