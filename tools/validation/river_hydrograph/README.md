# The full river spill hydrograph

The separate [full field-curve comparison](FIELD_CURVES.md) now retains
early, late and unarrived mass against nine Maryland tracer releases,
tests independent bridge-velocity proxies, and records source-verified
Willamette and historical Mossdale targets. The Sacramento publication
experiment below remains unchanged; numerical recovery is not field validation.

`run.py` runs `fdmr_compute::river::RiverTracer`, the browser's actual river
engine, through changing daily published fields. The Python `RiverParcels`
binding exposes the timestamp and mass of every parcel that leaves the river.
The output retains that handoff series, an hourly mass-flux hydrograph, arrival
quantiles, mass still in the river and a conservation residual.

```sh
python tools/validation/river_hydrograph/run.py /path/to/fixed/publication pulse.json \
  --reach river --start 2026-12-03T18:15:00Z --days 14 --parcels 4000
```

Use a fixed publication directory. Each geometry and flow input is hashed.
Missing days, invalid fields and changing mixing/storage field availability
are errors; the benchmark does not silently extend a shorter forecast. A
quantile refers to the **total released mass**, so p95 remains absent when
more than 5% has not reached the boundary. Hourly peaks depend on bin width.

## Sacramento, December 3 publication

The checked publication is `20261203T1815Z.r2`: release at 100 m below the
upstream origin, 1,000 kg, 4,000 parcels spread across the channel. Each run
lasts 14 days. The endpoint is the published Sacramento reach boundary at
386.229 km. These are conditional predictions on the published flow scenario,
not measurements of an actual spill. Compact results are in `results.json`.

| Run | Median arrival, days | 95% arrival, days | Peak mass per hour | Arrived | Mass residual |
|---|---:|---:|---:|---:|---:|
| 60 s, seed 20261203 | 5.497 | 5.845 | 8.925% | 100% | 0 kg |
| 30 s, same seed | 5.495 | 5.837 | 8.350% | 100% | 0 kg |
| 60 s, seed 20261204 | 5.498 | 5.829 | 9.000% | 100% | 0 kg |

The timestep and sampling checks support the numerical arrival calculation.
They do not establish that the published velocities or mixing describe the
real river accurately. The current Sacramento publication supplies no
transient-storage ratio. This benchmark does not add an assumed one.

## What must improve before spill forecasts can be validated

- Compare release schedules and routed flows against downstream gauges on
  unseen events; distinguish wave travel from water and tracer travel.
- Check cross-sectional area, active width and velocity against measured
  channel sections at the flows being predicted. A stage fit alone does not
  establish water travel time.
- Use tracer arrival curves, including their late tails, to estimate storage
  exchange and mixing. Curvature and sinuosity should enter a sourced
  mechanism, tested against those curves, rather than an arbitrary multiplier.
- Carry this outgoing mass-time series into the Delta. Matching only its
  centroid or total mass would lose peak and tail information.
- Add diversion mass accounting and substance-specific reactions before
  interpreting this conservative-solute diagnostic as a particular spill's
  concentration or exposure forecast.

The production engine remains responsible for physics; this tool neither
reimplements its equations nor claims to solve these remaining field-data
constraints.
