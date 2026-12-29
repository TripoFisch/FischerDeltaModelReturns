# Dutch Slough and the western restoration

Use the original guest, stations, controls and scratch conventions in reproduce.md
and hydraulic.md. The name Dutch Slough here refers to California. The Dutch
laboratory in delft-study.md is a separate experiment.

## Routes and terrain

1. Rebuild the prior satellite crop receipt, then run marsh_scenes.py using the
same two August 2025 Sentinel-2 scenes. Preserve the result as dutch-imagery.json.
Use dutch_map.py, dutch_air.py, dutch_storage.py and dutch_cut.py. Use the aerial
image and anchor coordinates as visual checks. Vegetation can hide a tidal creek.
The four-connected optical classification is a low bound on visible water.
2. Check the [state restoration description](https://water.ca.gov/Programs/Integrated-Regional-Water-Management/Delta-Ecosystem-Enhancement-Program/Dutch-Slough-Tidal-Restoration-Project)
against the imagery. Discard the managed parcel and exclude existing reaches, pools
and represented ground. Survey the national terrain catalogue with surface_index.py
and topography.py with arguments new and old, separately. A footprint alone does
not verify acquisition after the breaches. For the state [hydroflattened survey](https://gis.water.ca.gov/arcgisimg/rest/services/elevation/SFBay_Delta_Zone3_Hydroflattened_2025_LIDAR/ImageServer)
use dwr_jersey.py and dwr_parcel.py. Apply the coordinate transform and vertical
conversion in the receipts, then tide_gate.py. Re-run the archive scripts only
in an isolated source acquisition step. Check source hashes before modeling.

## Instruments

The [2019 DWR report](https://water.ca.gov/-/media/DWR-Website/Web-Pages/Water-Basics/Drought/Files/Publications-And-Reports/EDB-Efficacy-Report_June-2019_ay11.pdf#page=66)
lists an older DSJ coordinate. The [USGS bed survey](https://pubs.usgs.gov/ds/1026/ds1026.pdf#page=12)
links DSJ to [11313433](https://waterdata.usgs.gov/monitoring-location/USGS-11313433/).
Compare the [Reclamation monitoring list](https://www.usbr.gov/mp/bdo/flow-wq-monitoring.html).
Coordinates can denote a bank installation, a station name or a cross-section.
Do not multiply the sample size for alternate listings.

For each of the six cases run stage274.py and profile274.py with the case slug
on the original water, retaining hydraulic and chemical identities. Use the
same discharge archive, conductivity screens, alternate positions and late
extensions. Run dsj_receipt.py then agency274.py. Positive and negative flow
are by channel convention. Site mean is the unweighted mean of six issue RMS
errors. A local linear interpolation of a profile is approximate. End-to-end
interpolation can give an entirely different result in nonuniform exchange.
The profile contains stage and discharge. A point velocity cannot be inferred
without the velocity distribution and local wetted section.

## Water and tracer

Run west_wet.py, west_grid.py, finer.py and storage_curve.py in order. Check
the connected footprint, stage offsets, grid statistics and whether the inlet
is represented. The storage curves are alternatives to the explicit grid.
Never add both. The estimated open area below low water uses a strict overlap
between visible water and wet topography, and can miss much of a hidden creek.

Run tidal_patch.py oct03 westland and then portal.py oct03 once each for portwide,
porttop and portten. Use port_flow.py oct03 portwide porttop portten and
subset_review.py westpore oct03 prior original westland porttop portten.
The old wide run and its expanded set of hydraulic diagnostics describe the
same geometry. Retain masks, 300-second volumes, 900-second measurement clock,
and raw forecast times. Nearest modeled reversal to each observed sign change
is only a timing diagnostic. A 638.9 m unresolved connection remains between
the mapped water and the grid portal. The trial is an upper bound on direct
exchange. The observed entrance is not a survey of the sill under water.

