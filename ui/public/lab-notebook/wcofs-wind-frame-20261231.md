# Can we repair the offshore wind frame once without rotating an old forecast twice?

[Sturgeon lab notebook](https://tripofisch.com/sturgeon/lab-notebook/wcofs-wind-frame-20261231.html) · Bay and coastal interfaces · 2026-12-31 · completed

Applying NOAA's grid rotation once improved wind estimates at both buoys over seven separate earlier forecast cycles. The raw files stayed unchanged. The weather and physical forecasts already issued keep their original scores.

## Question

Will one conversion at the cache reader align Sturgeon winds with geographic axes without changing the source arrays, ocean-current orientation or existing forecast history?

## Method

Freeze the prescribed NOAA rotation at the local model angle. Do not modify the raw archive writer or existing fields. Convert only WCOFS model wind as it leaves a box for mesh interpolation and as local wind samples enter the fit and direct held forecast inputs. Keep the NWS forecast on geographic axes. Check double rotation, sign, missing components and unchanged foreign products.

Independently fetch WCOFS forecasts issued at 03 UTC from 9 through 15 December 2026, at their eight supplied target times from +3 to +24 hours. Require the measured source dates and retained grid orientation at each exact model time. Use the nearest wet WCOFS point within 5 km of each buoy, and exact-time paired station speed and direction. Use every eligible pair. Evaluate raw, correct and double rotation. No temporal or spatial adjustment is permitted. Record incomplete sources.

Require improvement at both buoys over unrotated and double-rotated error, with at least 40 matching times per site and a complete 56-time model sample. Require source-computed speeds preserved within 0.000001 m/s, unchanged source arrays and unmodified NWS inputs. Exercise actual mesh, archive and held-forecast readers with the same source data. Retain prior predictions as published.

## Measured

Vector root mean square error, same-time pair count and angular offset at each station. Numerical speed and particle field checks must pass. This is correction of a documented coordinate error. It does not certify full forecast performance.

## Results

All 56 forecast windows passed time, grid, orientation and mask checks. The 9 to 15 December source cycles were separate from the 17 to 30 December diagnostic. No formula was fitted to either station.

At Bodega Bay buoy 46013, 55 matched samples gave a wind vector error of 5.31 m/s before and 3.88 m/s after conversion. Applying it twice gave 4.15 m/s. Six of seven daily launches improved.

At San Francisco buoy 46026, 56 samples gave 3.58 m/s before and 3.34 m/s after conversion. Applying it twice gave 4.38 m/s. Only four of seven launches improved. The mean angular offset changed from −6.6° to +14.4° over this interval, so the lower vector error does not mean direction always improved.

Maximum source speed change was below 4 × 10⁻¹⁵ m/s. The mesh result matched independent rotation at the source points within 0.00000048 m/s. Every raw file remained unchanged. All 90 checks passed across the new wind tests, coastal fields, current comparisons and native readers. The archive, current forecast boxes, missing components, unchanged ocean current vectors and already geographic NWS inputs were checked separately.

## Physics

The archive holds winds on the WCOFS grid axes. The forecast extension combines those with geographic NWS vectors. Training, stored observations used in the extension and the explicit floating-object wind must all use the same basis.

## Prediction

Evaluate unadjusted, exact-time vector errors over an earlier seven-day set of issued forecast hours. Use the official grid angle without fitting. The check cannot establish skill at a true 10 m sensor or assess 14-day hydrodynamics.

## Decision

Retain the WCOFS coordinate repair for the next release. Convert the local wind before mesh interpolation and at the extension's sampling point for archived and held winds. Keep the global wind continuation in research.

## Limitations

The earlier buoys were 1.45 and 1.76 km from the selected model points, with anemometers at 3.8 and 4.1 m above site elevation. Height and short-range weather variability remain sources of error. The candidate changes the basis for future wind-driven drift and the extension fit. A measured improvement in water currents or drifter paths has not yet been established.

## Reproduction

Use collect_rotation.py and independent.py with the frozen NOAA sensor snapshot, the original model period and the forecast hours listed in the methods. The actual live source metadata identify ROMS/TOMS 4.2. The NOAA FAQ has no stated version and is identified by URL, date and retrieval hash.

## Record history

- 2026-12-31 · Registered the seven earlier cycles and both station gates before scoring the candidate. Rejected fitting a rotation to the buoy errors.
- 2026-12-31 · Accepted the wind coordinate repair after the independent period met the predeclared gates. Previous issued fields, model scores and raw caches remain unchanged.

[Evidence and original files](https://tripofisch.com/sturgeon/lab-notebook/wcofs-wind-frame-20261231.html#evidence) · [Record](https://tripofisch.com/sturgeon/lab-notebook/records/wcofs-wind-frame-20261231.json)
