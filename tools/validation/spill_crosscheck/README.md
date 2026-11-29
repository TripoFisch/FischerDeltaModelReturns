# What floats, beside OpenDrift (issue #114)

A cross-check of how the engine moves what floats: windage and the waves' Stokes drift on top of the surface current. It is run against OpenDrift's OceanDrift (Dagestad et al. 2018, ref:dagestad2018), on cases whose answer is known exactly, with the same fields, the same wind and the same drift factor, and no diffusion.

OpenDrift is GPL version 2 only, which cannot be combined with our GPL-3 code. So it runs as a separate program in its own Python environment (`theirs.py`), and the engine never imports it (specification 9.4).

## Running it

```
python tools/validation/spill_crosscheck/run.py /path/to/opendrift-env/bin/python
```

`run.py` runs our side through `fdmr_py.MeshParcels`, the browser's own mesh tracer, on a 60 km square mesh with nodes every kilometre. It calls `theirs.py` for OpenDrift's side. It writes `results.json` here and `ui/public/spill_crosscheck.json`, which the check page shows. Last run: OpenDrift 1.14.12, 29 Nov 2026. CI holds our side to `results.json` (`python/tests/test_spill_crosscheck.py`); OpenDrift is not installed there.

Both sides work on one plane: an azimuthal equidistant projection (WGS84) about 37.75 N, 122.75 W. Our x and y are metres on it; OpenDrift's end points are projected onto it.

## The cases (12 hours each)

| Case | Fields | Exact end point |
|---|---|---|
| `wind` | current 0.2 m/s east; wind 10 m/s from the south; 3% windage | 8,640 m east, 12,960 m north |
| `eddy` | a solid-body eddy turning once in 12 h about a point 5 km east; no wind | back at the start |
| `stokes` | still water; surface Stokes drift 0.05 m/s east | 2,160 m east |

## Results

| Case | Ours from exact | OpenDrift from exact | Ours from OpenDrift |
|---|---|---|---|
| `wind` | 0.0 m | 8.2 m | 8.2 m |
| `eddy` | 0.4 m | 0.4 m | 0.0 m |
| `stokes` | 0.0 m | 0.4 m | 0.4 m |

- **The two agree** to under 10 m over 12 hours, out of 2-16 km of drift.
- **OpenDrift's 8 m in `wind`** comes from the plane, not the model. OpenDrift's constant reader gives the current and the wind toward true east and north. The plane's axes turn away from true east and north off its central meridian, about 0.06 degrees 8 km east of it. Over a 15.6 km drift, that turning is about this much.
- **The eddy's 0.4 m** on both is the time-stepping of a curved path (ours: midpoint steps; OpenDrift's: Runge-Kutta at 60 s).

## Not compared

- **Stranding.** OpenDrift strands what reaches a coastline it reads from a landmask. Our engine strands on the mesh's shore edges, typed by ESI bank. The two would need one shared coastline first.
- **Windage drawn over a range.** Our engine draws each parcel's windage between 1% and 4% (GNOME's default, ref:zelenke2012). Here both use one fixed value, so the end points can be compared.
- **Weathering.** Evaporation and emulsion are not part of this check: only where what floats is carried.
