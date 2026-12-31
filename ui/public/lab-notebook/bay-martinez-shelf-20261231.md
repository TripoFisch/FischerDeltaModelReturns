# Where does the measured shelf end at Martinez?

[Sturgeon lab notebook](https://tripofisch.com/sturgeon/lab-notebook/bay-martinez-shelf-20261231.html) · Bay and coastal interfaces · 2026-12-31 · completed

Two measured tracks bracket the Martinez shelf. The pier’s default range lies on the channel side. Sampling at fixed elevation helped the northern stations but hurt the Oakland primary measurements.

## Question

Can independent measurements separate a bank-position error from an instrument-location error at Martinez?

## Method

Use original single-beam soundings from the US Army Corps of Engineers archived by California DWR. Compare the shelf with independent NOAA Office of Coast Survey BlueTopo source flags, the local tidal datum and wharf orientation on a 2022 NAIP orthophoto.

Check the two-beam interpretation against the June header and verified six-minute water levels. Test the local depth reference, contour shifts and fixed-elevation sampling without changing prescribed transport. Repeat the location rule at the three other meters.

## Measured

Count distinct elevations, identified track segments, shelf crossings and actual distance from a measurement. Measure two-hour vector error in cm/s against 2,066 Martinez default-range observations after spin-up. Compare primary bins and full profiles by site, phase and time half.

Use the same operators on the coarsened NOAA analysis and its Sturgeon historical discharge correction. Account for clustered dates using paired 14-day block resampling.

## Results

California DWR supplied 4,838 USACE sounding records with 3,744 unique XYZ triples and 3,742 distinct horizontal positions. Fourteen inferred cross-channel segments remained. Neither a 10 m nor a 25 m gap rule identified a sounding within 99 m of the default bin.

The two nearest shelf-crossing segments bracket the meter by 198 and 410 m along the wharf. The 9.189 m contour was about 20 m behind the pier reference on both lines. It was 10.5 and 8.7 m farther toward land on the corresponding chart. The meter's default range extends about 65 m toward the water.

One day of NOAA headers gave a fixed 56.8° heading. The visible wharf edge in the 2022 orthophoto is about 60° true. The public record leaves the exact beam axis unresolved.

Adopting the local datum changed the chart profile error from 22.95 to 22.93 cm/s. Replacing the common middle with the two measured lines increased it to 23.56 in the default width and 24.03 at twice the width. Both losses appeared in both halves.

The hypothetical dual-beam observation increased the interpolated profile error from 28.33 to 28.57 cm/s. All alternative horizontal angles also worsened their matched reference.

Keeping the beam at a fixed elevation above a varying bed reduced error from 22.93 to 22.74 cm/s on the chart. The same operator on the uncorrected NOAA source reached 22.46. Inferring upward tilt from the header would omit 25,140 reported range-time pairs. Its apparent gain is invalid.

Transferring the neighboring contour discrepancy shifted the break 9.93 m toward the water and reduced error by 0.08 cm/s. Transferring the actual neighboring contour positions instead shifted the break toward land and increased error by 0.13 cm/s. Neither resolves the unsurveyed section at the meter.

At 239 six-minute times with both verified water levels and reported outer-range currents, a simple upward-roll interpretation put both rays above the water every time. This invalidates that interpretation. It does not discredit the current measurements.

Using the physical bed at each measurement location helped Southampton’s primary comparison by 0.04 cm/s, but increased error by 0.01 at Oakland Outer and 0.19 at Oakland Inner. At Martinez the fixed-elevation and discrepancy shift together gave 22.67 cm/s against 22.41 for identical treatment of the raw archive.

## Physics

All pressure-sharing alternatives closed within 2 × 10⁻¹⁴ m²/s. The observed water level excludes a simple rising interpretation of the header roll. The actual shelf position at the pier remains unresolved.

## Prediction

Fixed elevation reduced nominal Martinez error by 0.19 cm/s, with a paired resampling range of 0.16–0.22. The uncorrected source remained closer. The rule did not transfer consistently to the two Oakland primary bins.

## Decision

Keep the operational geometry and currents. Seek the as-built sensor orientation and independent depth measurements through the pier before using a new local contour or height rule.

## Limitations

The closest sounded point was 99.8 m from the nominal meter target and 367.6 m from the shallow mesh corner. Neither depth was directly measured. The source date labels disagree and the vertical field unit is inferred. At 3,273 locations with measured chart elevations, the median mismatch was 0.45 m using survey feet versus 30.36 m using metres.

Only one sampled day supplied instrument headers. Without the deployment drawing and signed reference frame, true and magnetic bearings cannot be separated reliably. The public angle is not itself a confirmed beam direction.

These are historical comparisons using data seen in earlier experiments. They cannot establish fresh forecast skill or a win against NOAA’s full three-dimensional model.

## Reproduction

Use the frozen Bay archive and the previous profile study’s cache, then run the commands in this study’s README. Source checksums, dates, paired numbers and alternative assumptions accompany the evidence.

## Record history

- 2026-12-31 · Registered the Martinez shelf and instrument study before obtaining additional survey profiles.
- 2026-12-31 · Registered the bearing and survey tests after the metadata probe. No velocity outcomes enter these physical checks.
- 2026-12-31 · Registered duplicate, unit and crossing checks after the inventory and orthophoto orientation review.
- 2026-12-31 · Registered bracketed geometry and conditional beam reconstruction after locating the shelf.
- 2026-12-31 · Registered two alternate approaches after the old section and dual-beam tests regressed.
- 2026-12-31 · Registered full header support and transfer checks after the first elevation and contour alternatives.
- 2026-12-31 · Completed the four-site transfer and checked all 239 matched six-minute timestamps. Retained the existing model.

[Evidence and original files](https://tripofisch.com/sturgeon/lab-notebook/bay-martinez-shelf-20261231.html#evidence) · [Record](https://tripofisch.com/sturgeon/lab-notebook/records/bay-martinez-shelf-20261231.json)
