# Can we predict what the current meter actually samples?

[Sturgeon lab notebook](https://tripofisch.com/sturgeon/lab-notebook/bay-current-layers-20261231.html) · Bay and coastal interfaces · 2026-12-31 · completed

Separating shallow and deep flow helped some current meters, but the gains depended on location. The strongest Martinez gain rests on interpolated bed geometry. Keep the existing velocity field.

## Question

Can we describe currents at individual depths without changing the total channel flow?

## Method

Compare the historical Sturgeon and NOAA fields with NOAA PORTS vectors. Test transport-preserving changes in velocity profile.

Hold each two-hour modeled column transport fixed and reconstruct vertical currents from roughness, bed drag and shear diffusion. Use the same operators on the coarsened NOAA analysis and on that field with Sturgeon’s historical freshwater correction.

Compare 32 horizontal ranges at Martinez and 26 vertical bins across the three downward-looking instruments. Reserve the first seven days for spin-up. Separate the two chronological halves, flood, ebb, slack and reversal.

Use NOAA BlueTopo bed relief to compare pressure sharing across the channel and closed circulation inside individual triangles. Test rotation, modeled wind, reversed wind, and a bank split determined by depth and uncertainty alone. Check NOAA survey flags independently.

## Measured

Two-component velocity error in cm/s at actual sensor bins, shear across bins and conservation of the water column.

The scoring period after spin-up supplied 2,066 matched times at Martinez, 1,717 at Southampton Shoal, 342 at Oakland Outer Harbor and 2,053 at Oakland Inner Harbor. Compare the changes with 2,000 paired resamples of 14-day blocks.

## Results

NOAA supplied 102 of the 104 requested station weeks. Oakland Outer Harbor had no available current record for 20 November through 3 December. All four default bins retained the same sample counts across the comparisons.

On Sturgeon’s historical field, a 24-layer momentum calculation reduced the default-bin vector error from 25.30 to 24.06 cm/s at Martinez, 20.81 to 20.65 at Oakland Outer and 13.97 to 13.40 at Oakland Inner. Southampton worsened from 13.86 to 14.08 even as its upper-to-lower shear error fell from 30.48 to 24.06. Doubling resolution gave 14.09.

Applying the same calculation to the uncorrected NOAA analysis gave 23.60, 20.57, 13.39 and 12.90 cm/s respectively. It remained ahead at all four default bins. Stronger ebb mixing reduced the Sturgeon errors at both northern stations, to 23.76 and 13.63, but worsened Oakland Outer to 21.15. Stronger flood mixing helped Southampton shear and worsened its primary bin.

With surveyed bed shape and time-dependent drag plus the log profile, Martinez improved from 25.30 to 22.95 cm/s and its cross-range contrast from 27.39 to 22.73. Doubling width gave 23.05 at the default range. Oakland Outer and Inner improved to 20.16 and 13.70. Southampton worsened from 13.86 to 14.74, or 16.21 at double width. All section transports closed within 3 × 10⁻¹⁴ m²/s.

Uncorrected NOAA with identical pressure sharing and profile still led at Martinez, 22.64 cm/s, and at Southampton, 13.45. Changing sensor sampling alone cannot resolve the discharge correction’s cost in point speed.

The wind-driven profile with pressure sharing gave 22.74 cm/s at Martinez against 22.42 for identical sampling of the uncorrected source. Reversing the modeled wind direction slightly improved the standalone wind calculation at all four stations. That fails the test of a wind explanation.

Interpolating at actual meter positions and adding a closed circulation with log shear reduced Oakland Outer to 18.98 cm/s and Inner to 12.49. It increased Martinez to 33.96 and Southampton to 14.11. The 3.08 m mesh corner accounted for 92.7% of the Martinez squared-error increase from linear interpolation alone. This isolates a velocity contribution, without proving the depth is wrong.

NOAA’s source flags identify only 21.9% of the Martinez triangle and 43.7% of its shorter strip section as measured. The triangle fraction was 95.1% at Southampton, 99.8% at Oakland Outer and 97.4% at Oakland Inner. The default Martinez chart pixel is interpolated and the shallow corner is generalized.

With a common bank and channel rule, the edge-preserving correction improved the interpolated log profile in both halves at Southampton and Oakland Outer. Overall error fell from 14.23 to 14.08 and 18.99 to 18.22 cm/s. Oakland Inner worsened from 12.78 to 13.34. With the identical rule, the uncorrected NOAA source gave 12.94, 18.15 and 13.35 respectively.

The strict support check withheld the Martinez split. Exploring it anyway, two-band drag and the log profile gave 22.99 cm/s against 22.63 for the uncorrected source. Directly selecting matching triangle corners gave 23.23, but the normal transport at a sampled edge changed by as much as 2.35 m²/s. Preserving the edge flux raised error instead, from 28.33 to 30.07.

## Physics

Pressure sharing preserved total modeled flow and closed circulation preserved the flow through each triangle side. Directly selecting corners in the same depth class changed edge flow, despite conserving the triangle average.

## Prediction

The strongest estimated Martinez reduction depends on an interpolated bank. Across the better-supported meters, one common bank rule improved two depth comparisons and worsened the third. The uncorrected source generally remained closer.

## Decision

Keep the existing model and scorecard. Obtain independent measurements of the Martinez shelf break and pier beam orientation. Test through-flow across adjacent triangles on a fresh issue before reconsidering a velocity change.

## Limitations

A two-hour historical analysis cannot establish forward forecast accuracy.

The historical source is a coarsened depth average. This comparison does not measure the published three-dimensional NOAA forecast. The two halves share a study design and earlier work saw the default bins.

A range bin at the sideways Martinez instrument describes distance from the pier. Treating these as 32 different depths would invent a shear profile.

BlueTopo proxy depths use one reference water level. The chart and deployment differ by 4–5 m at Martinez and Oakland Inner. The Martinez transverse direction is inferred from connected water at twice the cell width. Its two sides tied on wet length at the smaller width. The wider section contains interpolation and a reported uncertainty as high as 10.12 m.

The same meter data informed later research questions. The time splits and block intervals remain diagnostics. Neither captures unknown instrument bias, the assumed beam bearing or changes in the bed after older surveys.

## Reproduction

Use the study README and the frozen 20 June to 16 December 2026 two-hour archive. Compare NOAA source checksums and deployment records before reusing these scores. The final audit independently checks the shared controls and attributes interpolation errors.

## Record history

- 2026-12-31 · Registered the meter-depth, drag and mixing comparisons after the historical pressure checks.
- 2026-12-31 · Fixed the mixing law, roughness range, phase and bin support tests before computing errors.
- 2026-12-31 · Registered the lateral pressure and bed-shape test after the public atlas header was inaccessible. Switched to the original NOAA survey product.
- 2026-12-31 · Registered geometric contrast and wind-driven shear after a width-sensitive loss at Southampton. Added paired 14-day block resampling.
- 2026-12-31 · Registered actual within-triangle sampling and survey-driven circulation before testing any interpolated scores.
- 2026-12-31 · Registered exact vertex accounting after the Martinez interpolation loss, before attributing it to the shallow corner.
- 2026-12-31 · Added a metadata audit of measured and interpolated bed elevations. A zero contributor code alone cannot determine coverage.
- 2026-12-31 · Registered a common geometry-only split after identifying the Martinez corner and chart support limits. Strict and exploratory results must be distinguished.
- 2026-12-31 · Closed all trials with matched clock and transport checks. Retained no new velocity adjustment.

[Evidence and original files](https://tripofisch.com/sturgeon/lab-notebook/bay-current-layers-20261231.html#evidence) · [Record](https://tripofisch.com/sturgeon/lab-notebook/records/bay-current-layers-20261231.json)
