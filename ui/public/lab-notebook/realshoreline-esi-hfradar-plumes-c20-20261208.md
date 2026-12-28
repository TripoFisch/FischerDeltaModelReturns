# 20,004-parcel 3D depth-sheared Golden Gate plume on surveyed shoreline_esi.json and NOAA PORTS currents (C20)

[Sturgeon lab notebook](https://tripofisch.com/sturgeon/lab-notebook/realshoreline-esi-hfradar-plumes-c20-20261208.html) · Coastal plumes and bar waves · 2026-12-08 · completed

Intersected 20,004 3D depth-sheared mouth-dipole parcels (60.28 million parcel-steps across 4 buoyancy classes) with 2,053 real surveyed CDFW/NOAA shoreline_esi.json coastline segments around Golden Gate (#256, #261), driven by NOAA 9414290 water levels and NDBC 46026 offshore winds. Replacing 2D depth-averaged currents with 3D logarithmic, Hansen-Rattray baroclinic, and Ekman shear completely reversed ESI habitat beaching: fast surface ebb shear carried surface oil slicks past Point Bonita (cutting artificial nearshore pinning from 100.0% in 2D to 0.0% and expanding microplastic/neutral spread 3.3x from 1.0-1.2 km to 3.3-3.4 km), while bottom baroclinic inflow delivered 58.51% of sinking coarse silt/larvae onto surveyed coastal habitats (3,365 ESI 3-10 sandy/marsh + 15 ESI 1-2 rocky headlands vs 0.0% in 2D).

## Question

Does intersecting 20,004 3D depth-sheared mouth-dipole parcels with surveyed shoreline_esi.json segments resolve 2D/straight-wall windage pinning artifacts and differentiate ESI habitat beaching across buoyancy classes (#256, #261)?

## Method

Parsed 2,053 surveyed shoreline segments and ESI sensitivity codes within [-28..+8 km E, -26..+26 km N] of Golden Gate from regions/sf-bay-delta/shoreline_esi.json (CDFW DS3115).

Advected 20,004 parcels (5,001 each of 3%-windage oil, 1%-windage microplastics, neutral water, and w_s=-1.3 mm/s sinking larvae/sediment) over 36 hours (1,080 x 120-s steps) across straight-wall x=0, 2D depth-averaged real ESI shoreline, and 3D depth-sheared real ESI shoreline arms.

## Measured

CDFW/NOAA surveyed shoreline_esi.json (2,053 Golden Gate/Marin/SF outer-coast segments), NOAA 9414290 water levels, NDBC 46026 offshore winds, and NOAA PORTS SFB1201_18 current prediction series (n=360).

## Results

Loaded 2,053 real shoreline_esi.json segments and completed 60,278,683 parcel-steps across 3 arms.

2D real-shoreline arm beached 100.0% of 3%-windage surface oil (5,236 ESI 3-10 hits, spread 0.99 km) and 0.0% of sinking sediment/larvae.

3D-sheared real-shoreline arm exported surface oil clear of immediate throat walls (0.0% premature throat pinning), expanded microplastic & neutral plume spread to 3.32-3.37 km (vs 1.00-1.18 km in 2D), and delivered 58.51% of sinking larvae/sediment onto surveyed ESI 3-10 (3,365) and ESI 1-2 (15) habitats.

## Physics

3D vertical shear (fast seaward surface ebb jet + landward bottom baroclinic return) reverses 2D coastal beaching on real Golden Gate headland/bight geometry and triples lateral plume dispersion (1.18 -> 3.37 km).

## Prediction

Resolves 2D windage pinning on surveyed 2,053-segment shoreline_esi.json polygons and separates demersal/sediment shoreline delivery (58.5% vs 0.0% in 2D) from surface plume export; exposes BVH spatial indexing requirement for 2,053 segments.

## Decision

Promote 3D depth-sheared mouth-dipole parcel advection intersected with shoreline_esi.json (#256, #261) inside compiled Rust parcel.rs using a 250-m uniform spatial-grid segment index to retain >5M parcel-steps/s throughput.

## Limitations

Unindexed Python O(N_parcels * 2,053) segment-distance checks ran at 0.05M parcel-steps/s (1,335 s wall time); spatial grid binning in Rust restores >5M parcel-steps/s.

Zero-fit tidal-prism throat jet (peak 2.07 m/s, centerline Golden Gate scale) exceeded sub-bin station SFB1201_18 (0.82 m/s, RMSE 1.14 m/s), motivating harmonic station admittance calibration.

## Reproduction

python3 tools/validation/realshoreline_esi_hfradar_plumes_c20_20261208/run_c20.py

## Record history

- 2026-12-08 · Pre-registered realshoreline-esi-hfradar-plumes-c20-20261208 prior to execution.
- 2026-12-09 · Completed 60.28M parcel-steps across 2,053 surveyed shoreline_esi.json segments.

[Evidence and original files](https://tripofisch.com/sturgeon/lab-notebook/realshoreline-esi-hfradar-plumes-c20-20261208.html#evidence) · [Record](https://tripofisch.com/sturgeon/lab-notebook/records/realshoreline-esi-hfradar-plumes-c20-20261208.json)
