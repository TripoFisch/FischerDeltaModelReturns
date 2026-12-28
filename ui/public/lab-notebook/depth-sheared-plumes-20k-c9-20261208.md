# 20,000-parcel 3D depth-sheared mouth plumes with v3 dipole at Golden Gate and Columbia Mouth (C9)

[Sturgeon lab notebook](https://tripofisch.com/sturgeon/lab-notebook/depth-sheared-plumes-20k-c9-20261208.html) · Bay and coastal interfaces · 2026-12-08 · completed

Coupled a 3-parameter vertical velocity profile (log-law + Hansen-Rattray bottom baroclinic inflow + surface windage) with the sub-millisecond v3 Wells-van Heijst translating ebb dipole across 20,004 Lagrangian parcels at Golden Gate and Columbia Mouth (6.1-10.5M parcel-steps/s, 5.82 s total). Vertical shear separates next-flood return by 2.65x-3.12x across buoyancy classes (54.7% Golden Gate and 49.1% Columbia return for sinking sediment/larvae vs 20.7% and 15.8% for neutral water and 0.0% for 2D depth-averaged dipoles).

## Question

How strongly does 3D vertical shear + baroclinic bottom inflow coupled to the analytical v3 ebb dipole alter estuarine flood return, Taylor-Elder shear dispersion, and coastal beaching across buoyancy classes at Golden Gate and Columbia Mouth (#261)?

## Method

Simulated 10,002 parcels at Golden Gate (W=1,600 m, H=48 m, u_tide=1.85 m/s, Q=680 m3/s) and 10,002 parcels at Columbia Mouth (W=3,200 m, H=16 m, u_tide=1.65 m/s, Q=5,200 m3/s) over two full M2 cycles (dt = 120 s) across surface oil floaters (+3% windage), turbulent-diffusing neutral water, and -1.2 mm/s sinking sediment/larvae.

Compared (A) 1D reversing pipe, (B) 2D depth-averaged v3 dipole + alongshore crossflow, and (C) 3D depth-sheared u(z,t) + v3 dipole.

## Measured

Throughput (million parcel-steps/s), offshore ejection fraction, flood-return fraction of ejected parcels, coastal beaching fraction (|y| > 0.55 W at x >= 0), longitudinal spread (km), and final vertical center of mass z/H.

## Results

Vectorized 3D-sheared + v3 dipole tracking achieved 10.51M parcel-steps/s at Golden Gate and 6.07M parcel-steps/s at Columbia Mouth (5.82 s total).

At Golden Gate, 3D shear returned 54.71% of sinking parcels and 20.67% of neutral water (vs 0.0% in 2D depth-averaged dipole) and increased longitudinal dispersion spread from 1.04 km to 14.58-20.54 km.

At Columbia Mouth, 3D shear returned 49.07% of sinking parcels vs 15.75% of neutral water, with 33.8%-41.2% coastal beaching.

## Physics

Supported: bottom baroclinic convergence selectively re-entrains negatively buoyant sediment/larvae (49-55% return) while surface-intensified dipole jets eject upper-column water (6-10M parcel-steps/s).

## Prediction

Kinematic multi-class plume physics benchmark; direct HF-radar/drifter trajectory scoring deferred to #256/#261 integration.

## Decision

Promote 3-parameter vertical shear + v3 dipole streamfunction kernel for depth-aware spill, sediment, and larval tracking (#261).

## Limitations

Straight coastline idealization (x = 0) with steady +5.5..+6.5 m/s onshore windage held z/H ~ 0.998 surface oil floaters near the mouth stagnation line; production runs must intersect real shoreline_esi.json coastline geometry.

## Reproduction

python3 tools/validation/depth_sheared_plumes_20k_c9_20261208/run_c9.py

## Record history

- 2026-12-08 · Pre-registered depth-sheared-plumes-20k-c9-20261208 prior to execution.
- 2026-12-08 · Completed 20,004-parcel Golden Gate and Columbia Mouth 3-arm vertical shear and dipole evaluations.

[Evidence and original files](https://tripofisch.com/sturgeon/lab-notebook/depth-sheared-plumes-20k-c9-20261208.html#evidence) · [Record](https://tripofisch.com/sturgeon/lab-notebook/records/depth-sheared-plumes-20k-c9-20261208.json)
