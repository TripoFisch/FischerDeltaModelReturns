# Can timely weather forecasts fill the missing Bay wind for floating objects?

[Sturgeon lab notebook](https://tripofisch.com/sturgeon/lab-notebook/bay-native-wind-20261231.html) · Bay and coastal interfaces · 2026-12-31 · completed

One dated forecast supplied all 336 hours at 9,387 Bay and coastal nodes. The existing Bay wind stops and the offshore wind repeats. Blending the forecasts separately exposed a spatial mismatch.

## Question

Which wind values reach the transport calculation, where does support end, and can a separately acquired forecast provide the remainder without altering the previous issue?

## Method

Inspect the 31 December 01:15 UTC package, its numerical wind arrays, the recorded NWS weather forecast in the private issue snapshot, and direct floating-tracer handling in Rust. Distinguish real forecasts, held or repeated values, mean stress, absent samples and missing-weather fallbacks. Preserve every original field.

Try the NOAA GFS 0.25° vector wind at ten metres from a single prior 18 UTC 30 December run for a new 06 UTC issue on 31 December. Select U and V on three-hour knots through day 14. Reject any missing component, time, grid, layer, unit, issue, forecast lead, spatial coverage or partial pair. Use NOAA public GRIB object indexes and bounded byte ranges. Save the actual receipt timestamp, source metadata and digests. Never assign information gathered later to the earlier package.

If this issue is unavailable, test a preceding complete 12 or 06 UTC source within its published range or the GEFS control on its own complete six-hour sequence. Keep these products separate. An incomplete collection has no operational authority. No extrapolation beyond the supplied window or to unsupported cells.

Verify a spatially and temporally interpolated vector field only inside the backing grid, using the measured forecast components, never interpolation of compass bearings. Keep original finite source winds at earlier times. Check all native mesh nodes through 336 hours in a private, separately timed study and verify the serialization and actual tracer path before any integration.

Record the independent value and limitations of the existing NWS forecast. Do not apply a regional offshore series uniformly to all cells as if it represented local measured wind. Do not change the hydrodynamic extension or substitute a weather estimate for measured improvement.

The frozen coast implementation carries the last physical wind as a constant after its native end. Test separate Bay and coast tails. Retain input values through each provider's last independent forecast. Use the componentwise global forecast afterwards. Compare a second alternative that adds the local vector difference at the last shared time and lets it decay exponentially on one three-hour input spacing. Keep this handoff experiment separate from new weather information. Record the first-hour discontinuity and boundary differences in both alternatives.

For a nominal 06 UTC launch use 336 subsequent targets. Verify both native carrier files and encoded private tail files. Test floating motion at depth-mean mesh centroids with one percent fixed windage against the same flow and zero windage. This isolates direct wind terms and does not produce a validated drifter track. Use an upper bound of 0.001 m/s for serialization or direct velocity errors. Never change an earlier issue or any held-out model result.

## Measured

Required vector coverage is every selected node at every hourly time. Count true input knots and interpolated hours separately. Reject any gap, timestamp mismatch, clipping or silent zero fill. Only actual observations with defensible measurement support can establish forecast skill.

## Results

At the time of the 01:15 UTC package the Bay supplied direct wind through 21 UTC on 1 January. The Rust tracer used zero direct wind after that limit. The coast carried its last field from 03 UTC on 2 January, with mean components 1.08 and −14.38 m/s in the source frame. The separate regression that extends water velocities uses a different wind input.

The private station snapshot records a Weather Service forecast for MTR 70,107 issued at 23:57 UTC on 30 December and collected at 02:21 UTC on 31 December. It continued through 02 UTC on 7 January. It was acquired too late to assign to the previous 01:15 UTC package.

NOAA GFS supplied 113 three-hour knots for the new 06 UTC window. The compact weather data were saved at 03:52:21 UTC and the private numerical trial at 03:53:25 UTC. It covered the missing 297 Bay hours and replaced the last 291 held coastal hours only in the private experiment. These included 99 and 97 true three-hour knots respectively. The rest are interpolated. The original package was untouched.

Every encoded vector was within 0.00024 m/s of its intended value. At the sampled release points, the Rust tracer reproduced the expected incremental motion to within 0.000003 m/s. The unchanged coastal control retained roughly 0.157 m/s RMS of direct drift at one percent windage. The unchanged Bay control had none after its wind record stopped.

The decaying offset reduced the first-hour jump from 2.65 to 1.23 m/s in the Bay and from 8.63 to 2.78 m/s offshore. However, it retained differences up to 10.45 m/s at shared vertices after both fields extended. The direct method stayed below 0.0004 m/s there. The 67 common nodes already differed by 7.92 m/s RMS during both providers' original overlap, prompting a separate frame test.

## Physics

Local currents respond to water level, stress and past weather. Direct drift of a floating object also depends on the air moving over the surface. The forecast regression and the explicit wind field are different inputs.

## Prediction

First establish component, time, spatial and issuance coverage. Check real observations only for prospective forecasts with genuine matching support. Prior analyses and agency predictions do not count as new measurements.

## Decision

Keep both wind continuations private. Resolve the offshore coordinate frame first. Test matched geographic winds at the boundary and compare the new tail to independent weather and floating trajectories before changing drift forecasts.

## Limitations

The uniform one percent windage is an isolation test. Neither it nor the gradient of an interpolated global forecast establishes real drift or forecast skill. Water movement, weather-driven mixing and sediment were unchanged.

This package precedes the WCOFS grid correction. The private comparison cannot be used to choose a final blending rule. It provides no new 14-day comparison with measured wind, weather or drifters.

## Reproduction

Use the first archived Sturgeon issue of 31 December 2026 and the 30 December 18 UTC GFS run. The linked methods describe the exact checks, capture timestamps, sources and reproduction requirements. A later run cannot substitute for this dated forecast.

## Record history

- 2026-12-31 · Registered the weather source, temporal selection and acceptance criteria before examining wind arrays or probing forecast availability.
- 2026-12-31 · Source inspection found zero drift from direct wind after the Bay field ends and an unchanged vector in the coast extension. Registered a separate continuity diagnostic before interpolating or fitting any weather fields.
- 2026-12-31 · The 06 UTC surface wind test passed its coverage and serialization checks. Retained it in research. The source-frame mismatch warranted a separate diagnostic.

[Evidence and original files](https://tripofisch.com/sturgeon/lab-notebook/bay-native-wind-20261231.html#evidence) · [Record](https://tripofisch.com/sturgeon/lab-notebook/records/bay-native-wind-20261231.json)
