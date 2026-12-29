# Where does connected Bay water differ from one square of averaged depth?

Do islands, parallel arms and salt ponds change the connected tidal volume when we keep separate waterways inside a grid square?

## Design

Use the versioned Sturgeon survey, decoded exactly as in the preceding strait study. Project onto a 60 m UTM zone 10N sample grid from the South Bay mudflats through San Pablo and Suisun bays. Use the previous 0.969 m estimate of San Francisco mean sea level relative to NAVD88 as a common approximation. Keep each valid pixel deeper than 0.1 m. Exclude the exterior ocean by terminating the connected grid near the Golden Gate, and end the east passage near Chipps Island. Include Richardson Bay and the northern San Pablo shore to the limit of the available wet bed. Outside water along the Pacific coast must remain disconnected. No added land bridges or artificial channel cutting.

Within each square control volume, label separate four-connected patches before aggregation. A patch has its own surface storage and can communicate across an edge only through a pair of adjacent wet pixels. A passage takes its section from the sum of face widths times the harmonic mean of the two pixel depths. Compare 600 m and 300 m aggregation. Test a 600 m single-patch shortcut, with dry cuts inside a square ignored but no new face crossing, and 600 m with the wet survey restricted to the mapped shoreline. Count surface area and water below the reference plane. Check both against totals on the retained 60 m pixels.

Use exact existing NOAA station metadata to assess support. Report the nearest connected 60 m sample and any dry segment on the mapped straight path. Require a connected sample within 500 m for a gauge estimate. Flag separations above 150 m, water cells missing at the observed point and straight crossings of mapped land. Do not move any station in response to the results. Treat the four current stations separately from tide heights. Check historical imagery and maps first for gross differences in shape.

## Evidence and decision

Publish the map, component counts, connected area, volume, uncertainty in the coastal and inland cuts, station checks, terrain hash and script. The two component-preserving resolutions must have identical integrated area and volume to numerical precision. Reject geometry that connects the open Pacific around the mouth, fails to reach Carquinez, or disconnects the inland outlet completely. If a geometry test fails, diagnose and preregister the alternative before modeling observations.

## Calendar and protection

Offline research alongside Sturgeon 2.1.3. Reuse the publicly identified terrain and the NOAA CO-OPS records from the earlier Bay strait and coastal shelf experiments. Do not request other measurements. Use the original annual windows and eligibility rules. The 2022 fit through December 28 drives the 2023 development and 2024 transfer replays. A separate 2020 fit through December 27 drives the earlier 2021 check. The clock cutoffs and region exclusions of those studies still apply. Do not use 2025 or protected C97, Delta or other holdout data. No deployment.

The timestamps constrain access in each reconstruction. Historical data may include corrections and do not establish actual first receipt. This is a new method on previously examined years. Those years are not new blind observations. Report every eligible gauge, current meter and failure. Distinguish depth-integrated flux from point readings and numerical conservation from agreement with the world. Do not calibrate against any evaluation window.

## Limits

The depth grid is a diagnostic approximation to a fixed shoreline aligned with local mean sea level. A modern compiled terrain can differ from the bed during any replay. Navigation structures, freshwater discharge, density, wind, waves, flood-dry migration and any subgrid conveyance below the sampling scale are unresolved unless separately registered.

Pairs of 60 m survey samples can miss channels, piers and barriers. Four-connectivity prevents corner-only links. Satellite images supply broad spatial evidence and cannot certify a wet flow path.
