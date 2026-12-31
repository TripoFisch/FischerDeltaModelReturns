# Which part of the water column reaches the current meter?

Registered 31 December 2026 before downloading multi-bin readings or scoring a new profile. The prior [Bay exchange study](../bay_exchange_20261231/EXCHANGE.md) compared one depth-averaged velocity with each station's default bin, so those four errors are known. Restoring the prescribed flow worsened them relative to the raw coarsened source. Test the physical observation separately from that historical discharge decision.

## Evidence and clocks

- Reuse the fixed 180 days from 20 June through 16 December 2026. Keep the same published mesh, coarsened NOAA analyses and historical Sturgeon pressure correction. Use the preceding study's observation clock, observations three minutes on either side or an exact simultaneous reading, no bridging of wider gaps.
- Use the [NOAA current API](https://api.tidesandcurrents.noaa.gov/api/prod/) weekly all-bin product and station deployment metadata for s06010 Martinez, s08010 Southampton Shoal, s09010 Oakland Outer Harbor and s10010 Oakland Inner Harbor. Primary bins are 16, 4, 2 and 2 respectively. Keep secondary sensors separate. Report missing support. A sideways instrument at Martinez samples horizontal ranges at one elevation. Never count them as independent depths.
- Down-looking sensors have nominal surface-referenced measurement depths. Use the instrument's measured total depth with the local surface anomaly, and test whether using the nearest mesh depth instead changes support. For the pier, preserve height above bed. Keep an observation only where the sensor is in water. Explicitly account for the meter’s distance from the nearest model point. All-bin evidence uses time-paired vectors, with no fits to meter values.
- Compare unmodified depth-averaged NOAA, historical Sturgeon and the same observation operator applied to both. NOAA here is the stored depth-average field, not a matched operational 3D forecast. No archive score is evidence of future skill. Report both 90-day halves independently. Previous work saw the default-bin measurements, so the latter half is a time split rather than a blind forecast.

## Physical alternatives

1. Resolve the velocity profile with a fixed positive roughness and a logarithmic law. Normalize over the water column so both horizontal transports are unchanged. Compare with uniform velocity and a fixed one-seventh power law. These are observation operators and cannot create more water.
2. Solve an unsteady vertical momentum balance with stress-free surface and quadratic bed drag. The inherited depth average constrains the pressure gradient. Compare the vector prediction at sensor depths through ebb, flood and reversal. Check the mean of every reconstructed vertical column.
3. As the higher-risk option, test a phase-dependent pattern of vertical mixing with stronger stirring on flood and weaker on ebb. Also test the reverse sign as a falsification control. [Northern Bay transects](https://www.usgs.gov/publications/interaction-lateral-baroclinic-forcing-and-turbulence-estuary) and [European estuary research](https://repository.tudelft.nl/file/File_6031b779-d522-4ac5-a746-1343a2228126?preview=1) identify different routes to asymmetry. A reversal alone cannot diagnose density-driven shear.
4. Separately test lateral sharing by the measured cross-section geometry where survey data permit it. Register the source, section placement, conservation and transfer checks before scoring those runs. Do not extrapolate the pier jet to a whole section.

## Decision rules

Measure east and north vector root mean square error in cm/s, vertical bin-pair shear error, and separate gaps, directional bias and reversals. Compare only identical observations on each contrast. Keep the primary bin as the main current score. Require numerical transport error below 10⁻⁹ m²/s, independent depths where available, and improvement against the current historical method in both halves with no material harm to the other sites. Report whether NOAA still wins. Require a separate prospective test and validated field propagation before any production change. No public model or web edits belong to this study.
