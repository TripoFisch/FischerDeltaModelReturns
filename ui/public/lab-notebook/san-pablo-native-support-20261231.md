# Does a conservative San Pablo correction stay smooth where it meets the shallows?

[Sturgeon lab notebook](https://tripofisch.com/sturgeon/lab-notebook/san-pablo-native-support-20261231.html) · Bay and coastal interfaces · 2026-12-31 · completed

The closed transport developed abrupt currents across shallow edges. It failed 898 of 1,341 checks. Independent sensors cannot verify the affected shallows.

## Question

Can the local streamfunction pass the existing coastal tests throughout the forecast? Can current meters or surface radar verify this trial?

## Method

Use the frozen first San Pablo perturbation. Verify locked files. Use the established coastal E3 criteria within this patch at all 336 hourly knots and intervening quarter hours. Include the boundary against a zero external correction. Sample speeds at each vertex, edge midpoint and centroid. Check the analytic velocity gradient at extreme depths per triangle and the tangential jumps on all internal and outer edges.

Reject if a sampled speed or analytic gradient exceeds twice the corresponding maximum in the same-time depth-mean carrier, if a tangential jump exceeds that carrier's peak speed, or if any cell or boundary transport error exceeds 0.01 cubic metres per second. Retain the preceding tighter relative volume and salinity gates. Exercise the native Rust tracer in a short-step test at actual triangle centers to check velocity sampling and sign.

Inspect the inventory of previously held radar products and the confirmed sensor locations only for spatial and temporal support. Require a finite east and north pair inside an actual patch triangle, with no nearest-point substitution. Report the preceding issue as coverage evidence alone. Only observations valid strictly after actual trial creation and coincident with an exact forecast target can qualify for prospective analysis. Keep products separate and never pool duplicate files.

Surface radar cannot establish accuracy of a depth mean on its own. Require either verified depth-mean observations or an independently specified operator that predicts the measured depth. Count actual shared samples and support by deep and shallow area. No protected or historical holdout values may be used.

## Measured

Expected 1,341 times. Record all failing times and criteria, maximum ratios, short-step displacement error and independent support.

## Results

All 1,341 water budget checks passed. Speed exceeded the prescribed limit 54 times, the interior gradient 582 times and the tangential jump 750 times. Some failures coincided. In all, 898 times failed at least one limit.

The highest sampled speed was 3.92 m/s. The worst same-time speed ratio was 2.89, gradient ratio 9.22 and jump ratio 2.84. The maximum jump on the outer edge was 3.86 m/s. The problem occurs even with zero extra water crossing that edge.

The Rust tracer sampled all 1,457 centroids correctly. The largest speed vector difference after 1/128 second was 0.000006 m/s. Using just the original velocity instead would miss about 0.089 m/s in root mean square.

None of the four active PORTS meter locations tested fall in the patch. The most recent available 500 m radar grid had 61 locations in it, with no valid paired vectors. Of 13 locations on the 2 km grid, one over deep water had paired vectors during 324 of 338 earlier hours. The latest held observations stopped at 23 UTC on 30 December. There were no shared forecast hours and no shoal observations in this inventory.

## Physics

A constant transport divided by the local depth may generate a large speed or shear over a steep shoal. Volume closure alone can conceal this problem.

## Prediction

Compare velocities to measured currents only if dates, positions, averaging depth and components are supported. Treat unsupported coverage as unavailable.

## Decision

Reject this redistribution. Keep the original carrier. Investigate face shear and the acceleration created by variable water depth separately.

## Limitations

The radar measures surface currents over a broad area. A depth-mean prediction requires a separate observation model to compare. Earlier hours establish the location of working instruments only.

The physical limits are engineering tests on sampled times. A passing sample cannot prove field regularity at every instant. The short tracer step validates code, without testing real drift over days.

## Reproduction

Run audit.py CYCLE SEALED_SHADOW RADAR_INVENTORY NEW_RECEIPT with the preceding files and unmodified prior-issue radar arrays and status records. The report contains all failing UTC times for each check, without merging duplicate data products.

## Record history

- 2026-12-31 · Registered before evaluating shear, edge jumps, particle displacements or past radar coverage.
- 2026-12-31 · Rejected the original streamfunction redistribution on shear, jump and speed. Identified a single deep radar point for a separately registered future diagnostic.

[Evidence and original files](https://tripofisch.com/sturgeon/lab-notebook/san-pablo-native-support-20261231.html#evidence) · [Record](https://tripofisch.com/sturgeon/lab-notebook/records/san-pablo-native-support-20261231.json)
