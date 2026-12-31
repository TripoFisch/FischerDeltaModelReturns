# Why do the Bay and offshore winds disagree at the same place?

[Sturgeon lab notebook](https://tripofisch.com/sturgeon/lab-notebook/bay-native-wind-axes-20261231.html) · Bay and coastal interfaces · 2026-12-31 · completed

NOAA reports WCOFS winds along the local model axes. Sturgeon was reading those components as east and north. Correcting the angle improved agreement at both offshore buoys on both weeks.

## Question

Is the boundary mismatch weather disagreement, a vector rotation, timing, or an interpretation error?

## Method

Test the private archived 31 December 01:15 UTC forecast package over its 14 historical days. Exclude records after 30 December 23 UTC. Verify the role of the source time, matrix orientation and 10 m units from source headers and numerical interpolation code. A trusted source declaration takes precedence over low fitted errors.

Compare wind at the two buoys 46013 and 46026, inland station SFXC1, and six available NOAA tide stations at San Francisco, Redwood City, Alameda, Richmond, Martinez and Port Chicago. Use their reported locations and heights. Select the nearest native point only within 5 km and report its offset. A location outside the supporting area with no nearby node is unscored. This is a wind comparison over air, separate from the movement of parcels in the water.

Use measured speed and meteorological direction at the same recorded UTC timestamp, only when both exist. Convert a direction from which wind blows to the signed velocity toward which it blows. Keep raw reported height and exposure. Report vector RMS error, speeds, component correlations, and circular mean angular discrepancy when both exceed 1 m/s. Report unadjusted readings as a proxy. Do not infer sensor accuracy or change the archive.

Compare raw, geometrically derived local grid-to-earth rotation and the inverse, plus sign reversal and exchanged-component diagnostics. Check time offsets of 3, 6, 12 and 24 hours in both directions on a common span. Separate the first and second seven days. Inspect both forecast providers geometrically and use only the independently measured wind observations for predictive diagnostics.

Require a source or numerical geometry explanation for any change and unchanged speeds under a proposed rotation. Verify independent dates and sites, no holdout access and no tuning. No promotion is authorized by this diagnostic.

## Measured

Archive time coverage, accepted and absent sensors, exact paired counts, station separations, error magnitudes, angular consistency, and the mismatch over all matching Bay and coast interface vertices.

## Results

NOAA's WCOFS fields file for 30 December 2026 at 03 UTC identifies ROMS/TOMS 4.2 and surface wind on grid axes. The grid's eastward rotation across the archived mesh is about 21 degrees. The published components reproduced those unrotated inputs to within 0.00022 m/s at the three checked forecast times. The valid times matched the source headers.

Of the nine stations, only buoys 46013 and 46026 had coastal mesh nodes inside 5 km. They were 1,451 and 1,327 metres from the nearest coordinate. On 336 hourly pairs at 46013, vector error dropped from 5.02 to 3.17 m/s. Signed angular bias changed from −25.8° to −5.0°. At 46026 the 333 pairs went from 4.34 to 3.19 m/s and −18.3° to +2.6°. The opposite rotation increased errors.

The first and second week both improved. No shifted time improved on the valid source time for the correctly rotated wind on the common span. The 67 shared points showed a smaller wind mismatch between products, 3.86 to 2.11 m/s over the historical window. During 46 issued overlap times the mismatch fell from 7.95 to 7.10 m/s. Those two products still differ materially.

Eight stations met the distance test on the separate Bay mesh. At the San Francisco buoy its error was 3.17 m/s and its signed angular bias was +3.2°. At shore stations the angular discrepancy varied. There is no physical reason to apply the offshore grid angle to Bay winds.

## Physics

Grid-relative east and north components can be rotated with respect to true east and north. A vector rotation must preserve speed and be established from the provider or grid before using station evidence.

## Prediction

Compare historical winds to measurements at exact matching times. Keep wind-height, position, averaging and sensor uncertainty explicit. No change selected from a score alone.

## Decision

Test a source-frame repair at the point where cached ROMS output enters Sturgeon. Keep the cache unchanged. Require a separate period and checks that the published wind, extension fit and forecast consume one rotation only.

## Limitations

Buoy anemometers are at 3.8 m and 4.1 m above their reference elevations. Model wind refers to 10 m and nearest grid points can be more than one kilometre away. The angles are a diagnostic. The vector errors include measurement height and exposure differences.

This historical check used published fields and local grid angles at their output nodes. Rotating before mesh interpolation is preferred. At the three direct source times this changed individual components by up to 0.00061 m/s relative to the nodal approximation. The result is not a forecast score or an assessment of oil trajectories.

## Reproduction

Run axes.py CYCLE SNAPSHOT_STORE GRID_DIR NEW_RESULT from the repository root. Use an empty new location for the original NOAA grid or a matching immutable grid cache. The published cycle and SQLite snapshot are private data. Earlier or later issues cannot reproduce this historical comparison.

## Record history

- 2026-12-31 · On the prior experiment the two providers differed by 7.92 m/s RMS during their physically supplied overlap. Registered the orientation and timing hypotheses before examining historical velocity pairs.
- 2026-12-31 · Source inspection confirmed raw grid components and land fill values. The verification kept the source hash and masked the land fill before checking vector lengths in double precision. The NOAA rotation improved both offshore buoy comparisons and warranted a release-candidate test.

[Evidence and original files](https://tripofisch.com/sturgeon/lab-notebook/bay-native-wind-axes-20261231.html#evidence) · [Record](https://tripofisch.com/sturgeon/lab-notebook/records/bay-native-wind-axes-20261231.json)
