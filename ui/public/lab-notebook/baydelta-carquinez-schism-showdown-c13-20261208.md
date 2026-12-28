# Surveyed Carquinez-Delta deep-trench 2L+shoal corridor and 2021 False River Barrier vs 3D SCHISM (C13)

[Sturgeon lab notebook](https://tripofisch.com/sturgeon/lab-notebook/baydelta-carquinez-schism-showdown-c13-20261208.html) · Delta salinity · 2026-12-08 · completed

Tested surveyed Carquinez Strait (-27.5 m) 2-layer + Suisun shoal bathymetry in a standalone 78-cell corridor (Suite C13-A) and evaluated C4 tidal-prism perimeter routing + C5 external BioSideCar Franks Tract SAV drag on the 2021 West False River Emergency Drought Barrier against measured CEMP gauges and 3D Bay-Delta SCHISM (Suite C13-B). In Suite C13-B (169 barrier days), C4+C5 cut 1D bare daily EC MAE by 64.7% at Bethel Island (476.1 -> 168.2 uS/cm, bias +11.5 uS/cm) and 48.8% at Bacon Island (235.3 -> 120.4 uS/cm vs 3D SCHISM 107.5 uS/cm), reproducing 3D SCHISM's BAC barrier effect (-81.8 vs -73.2 uS/cm). Suite C13-A proved that deepening Carquinez in a standalone corridor without the full 551-channel Delta tidal prism dilutes barotropic tidal excursion velocity, requiring layered.Coupled embedding.

## Question

Does restoring Carquinez Strait's surveyed -27.5 m scour trench resolve C4's Port Chicago/Mallard under-intrusion in a standalone corridor, and does combining C4 tidal-prism shoals with C5's external BioSideCar Franks Tract SAV drag improve 2021 False River Drought Barrier EC accuracy against measured CEMP gauges and 3D Bay-Delta SCHISM?

## Method

Built a 78-cell (52 km Carquinez-Suisun-Sacramento + 26 km San Joaquin) 2-layer PortSplitMinmod corridor comparing 1D constant dispersion, C4 rectangular bed + shoals, and surveyed -27.5 m Carquinez trench + shoals across Sep-Oct 2024 calibration and blind Nov-Dec 2024 storm windows.

Evaluated 169 barrier-installed days (2021-06-03 to 2021-12-31) of the 2021 West False River Emergency Drought Barrier (measured.csv vs 3D Bay-Delta SCHISM schism.csv) comparing 1D bare reservoir routing against C4+C5 (tidal-prism perimeter bypass + external fdmr_py.BioSideCar Franks Tract SAV interior choke).

## Measured

USGS 15-minute specific conductance at Benicia (11455780), Mallard/Port Chicago (11455508), and Jersey Point (11337190); CEMP daily EC and DWR 3D Bay-Delta SCHISM with/without-barrier runs at Bethel Island (BET) and Bacon Island (BAC).

## Results

2021 False River Barrier (BET): C4+C5 reduced 1D bare MAE from 476.13 to 168.21 uS/cm (-64.67%, bias +11.51 uS/cm; 3D SCHISM MAE 54.82 uS/cm, bias +22.94 uS/cm).

2021 False River Barrier (BAC): C4+C5 reduced 1D bare MAE from 235.25 to 120.42 uS/cm (-48.81%, vs 3D SCHISM 107.54 uS/cm) and matched 3D SCHISM's barrier protection delta (-81.8 vs -73.2 uS/cm; 1D bare -224.4 uS/cm).

Standalone Carquinez -27.5 m corridor beat 1D at blind Jersey Point (1,693.5 vs 2,995.4 uS/cm, -43.5%) with 3.2e-16 shoal mass error, but lowered Port Chicago mean EC (1,452.8 vs 2,883.8 uS/cm rect) due to halved standalone tidal velocity.

## Physics

Central Delta perimeter deflection by Franks Tract SAV + tidal-prism conductance is strongly supported; Carquinez -27.5 m baroclinic pumping requires full upstream 551-channel Delta tidal-prism coupling.

## Prediction

Cuts 2021 Drought Barrier 1D MAE by 64.7% (BET) and 48.8% (BAC, matching 3D SCHISM barrier delta within 8.6 uS/cm); standalone -27.5 m corridor keeps -43.5% Jersey Point gain vs 1D but under-intrudes Port Chicago without upstream prism.

## Decision

Promote external BioSideCar Franks Tract SAV + perimeter tidal-prism routing for Central Delta barrier simulations; embed Carquinez-Suisun 2L via layered.Coupled inside the full 551-channel Delta network rather than standalone.

## Limitations

Standalone 2L corridor omits the ~12,000 m3/s upstream 551-channel Delta tidal prism at Rio Vista/Jersey ports.

Default BioSideCar submerged_mat parameters kept Franks Tract SAV state elevated into December 2021 (0.9997) under mild 17.5 C baseline temperatures, motivating an autumn light/senescence threshold inside BioSideCar.

## Reproduction

python3 tools/validation/baydelta_carquinez_schism_showdown_c13_20261208/run_c13.py

## Record history

- 2026-12-08 · Pre-registered baydelta-carquinez-schism-showdown-c13-20261208 prior to execution.
- 2026-12-08 · Completed Carquinez 2L diagnostic and 2021 False River Barrier comparison against 3D SCHISM.

[Evidence and original files](https://tripofisch.com/sturgeon/lab-notebook/baydelta-carquinez-schism-showdown-c13-20261208.html#evidence) · [Record](https://tripofisch.com/sturgeon/lab-notebook/records/baydelta-carquinez-schism-showdown-c13-20261208.json)
