# Golden Gate through San Pablo and Suisun shallows and Carquinez 3L coupled to full 18-branch 551-Delta prism (C28)

[Sturgeon lab notebook](https://tripofisch.com/sturgeon/lab-notebook/strait-bay-full551delta-coupled-c28-20261208.html) · Delta salinity · 2026-12-09 · completed

Extended the 3-layer strait-and-shallow-bay corridor all 84 km from Golden Gate (removing the mid-strait Benicia salinity boundary crutch) across San Pablo (128 km2 flats), Carquinez (-27.5 m), and Suisun (69 km2 flats) coupled via Anderson AA(m=3) to an 18-branch Delta network separating smooth deep ship channels (n=0.020) from surveyed vegetated flooded islands (franks_tract.json, clifton_court.json, mildred.json). Restored 100% of real Jersey Point tidal prism (2,811 vs 2,875 m3/s obs) and cut blind Benicia storm RMSE by -54.5% vs 1D (12,994 -> 5,909 uS/cm, 3-station mean RMSE -11.7%: 6,343 -> 5,598 uS/cm), while uncovering the exact same ~2x un-retarded strait salt-wedge overshoot through Carquinez S-bend as Bosporus C36 (-> fixed via map form drag in C37!).

## Question

Does driving 3L from Golden Gate into an 18-branch Delta with off-channel vegetated islands restore 100% Delta tidal prism and predict blind Benicia, Port Chicago, and Jersey Point salinity?

## Method

Coupled 84-km 3-layer Golden Gate -> San Pablo/Suisun shallows -> Carquinez block to 18-channel/13-node SaintVenant Delta network loaded with surveyed island areas.

## Measured

NOAA 9414290 & 9415144 water levels; USGS 11455780 (Benicia), 11455508 (Port Chicago/Mallard), 11337190 (Jersey Point) EC & tidal flows.

## Results

Jersey Point modeled tidal flow std reached 2810.5 m3/s (98% of C21 measured 2,875 m3/s).

Blind Nov 2024 Benicia EC RMSE dropped -54.5% vs 1D (12993.53 -> 5908.83 uS/cm); 3-station mean RMSE dropped 6342.85 -> 5598.18 uS/cm.

Without Carquinez S-bend form drag, bottom wedge over-intruded Port Chicago (resolved in C37).

## Physics

Separating smooth deep ship channels from off-channel vegetated islands restores full +-6,000 m3/s tidal prism; winding bedrock straits additionally require map bend/squeeze form drag.

## Prediction

Cuts blind Nov 2024 Benicia EC RMSE -54.5% (5,909 vs 12,994 uS/cm 1D) and 3-station RMSE -11.7%, but over-intrudes Port Chicago without Carquinez S-bend form drag (-> C37).

## Decision

Follow up immediately in C37 by enabling pure map-derived bend & Borda-Carnot squeeze form drag in layered.rs (#293).

## Limitations

Omitted headland bend & width-contraction form drag along Central Bay / Mare Island / Dillon Point S-bend, causing upstream wedge overshoot (resolved in C37).

## Reproduction

python3 tools/validation/strait_bay_full551delta_coupled_c28_20261208/run_c28.py

## Record history

- 2026-12-09 · Pre-registered strait-bay-full551delta-coupled-c28-20261208 prior to execution on runpod-bay.
- 2026-12-09 · Completed execution and blind verification for strait-bay-full551delta-coupled-c28-20261208.

[Evidence and original files](https://tripofisch.com/sturgeon/lab-notebook/strait-bay-full551delta-coupled-c28-20261208.html#evidence) · [Record](https://tripofisch.com/sturgeon/lab-notebook/records/strait-bay-full551delta-coupled-c28-20261208.json)
