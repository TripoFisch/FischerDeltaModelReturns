# New York–New Jersey Harbor & the Tidal Hudson: data inventory and design (#302)

Sturgeon's fourth live shipping region: New York–New Jersey Harbor, the East and Harlem tidal straits, Newark and Raritan Bays, Kill Van Kull, Arthur Kill, Jamaica Bay, and the full 245 km tidal Hudson River waveguide to the physical head of tide at Troy Federal Dam.

The viewer opens centered on the **Brooklyn Bridge** (`-73.9969, 40.7061`, zoom `11.8`) with one invitation:

> *"Brooklyn Bridge over the East River strait — drop two particles here, six hours apart. Where does each one go?"*

Because the East River is not a river at all — it is a hydraulic tidal strait connecting Upper New York Bay (`The Battery`, driven from the Atlantic Bight) to western Long Island Sound (`Kings Point`, where the semidiurnal M2 tide arrives roughly 2.5 to 3 hours later with ~1.5× larger amplitude) — water under the Brooklyn Bridge reverses vigorously every six hours, sending one parcel north through Hell Gate toward Long Island Sound or the Harlem River around Manhattan, and the parcel dropped six hours later south past Governors Island and out through the Verrazzano-Narrows or westward through Kill Van Kull around Staten Island.

The region runs live in the runner's schedule (`hourly` at `:12`, `nightly` at `05:12 UTC`) and is served at https://tripofisch.com/sturgeon/ny-harbor/.

---

## 1. Hydrographic footprint and braided topology (`regions/ny-harbor/`)

Built from public-domain USGS NHD flowlines / navigational thalwegs (`ref:nhd`) and NOAA NCEI `1/9 arc-second` CUDEM topobathymetry (`ref:ncei_cudem`, datum `NAVD88`, `bed_max = -2.5 m` rejecting subaerial bridge decks and unpenetrated LiDAR water-surface returns), solved by Sturgeon's implicit Preissmann 1D network solver (`dt_s = 300 s`, `theta = 0.6`, zero-retune `Manning's n = 0.026` carried unchanged from Rhine–Meuse and Columbia):

- **Non-tidal Passaic River reach (`passaic`, 83.0 km) + 31 braided tidal channels + 4 single-counted intertidal/bay storage pools:**
  0. **Non-tidal Passaic River (`passaic`, `river-routing`):** Routed from USGS Chatham (`01379500`) past Pine Brook (`01381900`) and Little Falls (`01389500`) on USGS NLDI main-stem geometry and 1,082 surveyed USGS channel cross-section measurements (`bed_slope = 6.94e-4`, `ref:nhdplus`), handing parcels over Dundee Dam into `passaic-top` (`node = 17`) with zero double-counting of discharge.
  1. **Manhattan double-strait loop:** Upper New York Bay (`the-battery`) $\leftrightarrow$ Lower Hudson (`hudson-manhattan`) $\leftrightarrow$ Spuyten Duyvil (`spuyten-duyvil`) $\leftrightarrow$ Harlem River (`harlem-river-north`, `harlem-river-south`) $\leftrightarrow$ Hell Gate (`hell-gate`) $\leftrightarrow$ East River (`east-river-hell-gate`, `east-river-williamsburg`, `east-river-manhattan-bridge`, `east-river-lower` under the Brooklyn Bridge) $\leftrightarrow$ `the-battery`, continuing east past Hunts Point / Bronx River (`bronx-river`) and Throgs Neck (`east-river-rikers`, `east-river-throgs-neck`) to western Long Island Sound (`kings-point`).
  2. **Governors Island bifurcation:** Upper Bay Main Anchorage Fairway (`upper-bay-anchorage`) in parallel with Buttermilk Channel (`buttermilk-channel`).
  3. **Staten Island, Kill Van Kull, Arthur Kill, Newark Bay, & Raritan Bay loop:** The Narrows (`the-narrows`) $\leftrightarrow$ St George (`st-george`) $\leftrightarrow$ Kill Van Kull (`kill-van-kull`) $\leftrightarrow$ Bergen Point (`bergen-point`) $\leftrightarrow$ Newark Bay (`newark-bay-south`, `newark-bay-north`, `newark-bay-flats` pool `9.20 km²` net) receiving the tidal Passaic (`passaic-river`: Little Falls `01389500` + Saddle River `01391500`) and Hackensack (`hackensack-river`: New Milford `01378500`) $\leftrightarrow$ Arthur Kill (`shooters-bergen`, `arthur-kill-north`, `arthur-kill-south`) $\leftrightarrow$ Perth Amboy (`perth-amboy`, receiving tidal Raritan River `01403060`) $\leftrightarrow$ Raritan & Lower NY Bay (`raritan-bay-west`, `raritan-bay-east`, `ambrose-lower-bay`, `raritan-lower-bay` pool `48.00 km²` net) $\leftrightarrow$ `sandy-hook`.
  4. **Rockaway Inlet & Jamaica Bay lagoon:** `rockaway-sea` $\leftrightarrow$ `rockaway-inlet` $\leftrightarrow$ `jamaica-bay` (`jamaica-bay-marsh` pool `36.50 km²` net).
  5. **Full 245 km tidal Hudson waveguide:** `the-battery` $\rightarrow$ `spuyten-duyvil` $\rightarrow$ `tappan-zee` (`haverstraw-tappan-shoals` pool `12.80 km²` net) $\rightarrow$ `west-point` (Hudson Highlands constriction) $\rightarrow$ `poughkeepsie` $\rightarrow$ `albany` $\rightarrow$ physical head of tide at Troy Federal Dam / Green Island (`green-island`, `USGS 01358000`).

---

## 2. Open data inventory and single-counting audit

### Open sea level boundaries (`NOAA CO-OPS`, `NAVD88`, 6-minute)

| Station | Name | Role | Notes |
|---|---|---|---|
| `8531680` | Sandy Hook, NJ | **Atlantic Bight open boundary** (`sandy-hook`, `rockaway-sea`) | Live 6-min water level + harmonic forecast fallback (`tide_prediction`). Note: during Hurricane Sandy (`29 Oct 2012`), the gauge house failed at `23:36 UTC` (`3.175 m NAVD88`) prior to peak surge; historical Sandy validation reconstructs the post-`23:36 UTC` outer-Bight entrance strictly from outer-shelf `8534720 Atlantic City` + `8510560 Montauk` fitted only on pre-destruction timestamps (`<= 23:36 UTC`). |
| `8516945` | Kings Point, NY | **Western Long Island Sound open boundary** (`kings-point`) | Live 6-min water level + harmonic forecast fallback. Held blind in the outer-Sound (`8467150 Bridgeport` + wind setup) Hurricane Sandy arm (`C96D Arm 1`) to test both total crest lag (`+42 min` after The Battery) and early non-tidal surge peak (`>3 h` before total crest). |

### Interior held-out validation stations (never used to drive the live model)

| Station | Agency | Quantity | Role |
|---|---|---|---|
| `8518750` | NOAA CO-OPS | Water level (`NAVD88`), wind, water temp | **Held-out primary harbor check** at `The Battery, NY` |
| `8519483` | NOAA CO-OPS | Water level (`MSL`) | **Held-out strait junction check** at `Bergen Point West Reach` (Kill Van Kull / Newark Bay / Arthur Kill) |
| `8518962` | NOAA CO-OPS | Water level (`NAVD88`) | **Held-out mid-Hudson check** at `Turkey Point / Hudson` |
| `n06010` | NOAA PORTS | ADCP current velocity (`cm/s`, direction) | **Held-out strait current check** in `Kill Van Kull (LB14)` |
| `01376304` | USGS | Water temperature, specific conductance | **Held-out Hudson check** near Piermont / Tappan Zee |

### Watershed inflows and Rule 1 single-counting verification (`completeness_inventory.json`)

- **`USGS 01358000` (Hudson River at Green Island, NY, `42.7523° N`, `20,953 km²`):** Located `3.7 km` downstream of the Mohawk River confluence (`USGS 01357500` Mohawk at Cohoes, `42.7854° N`, `8,935 km²`). `01358000` already measures the combined Upper Hudson + Mohawk outflow over Troy Federal Dam; `01357500` is explicitly forbidden from simultaneous summation in `FORBIDDEN_NESTED_INFLOW_PAIRS` (`double_counted_watershed_km2 = 0.0`).
- **Newark Bay tributaries:** `USGS 01389500` (Passaic River at Little Falls, `1,971 km²`) + non-nested `USGS 01391500` (Saddle River at Lodi, `141.4 km²`, entering the tidal Passaic at Garfield below Dundee Dam) + `USGS 01378500` (Hackensack River at New Milford, `293 km²`).
- **Raritan & Bronx inflows:** `USGS 01403060` (Raritan River below Calco Dam at Bound Brook, `2,033 km²`) and `USGS 01302020` (Bronx River at NY Botanical Garden, `99.5 km²`), plus `525 km²` ungauged NYC/NJ coastal urban incremental runoff (`CN = 86`).

---

## 3. Operational comparison (`NOAA NYOFS`) and ecological side-car

- **Operational 3D benchmark:** NOAA operates `NYOFS` (`s3://noaa-nos-ofs-pds/nyofs/`), along with 37-constituent CO-OPS harmonic tide and tidal-current predictions (`NYH1920` Brooklyn Bridge, `NYH1924` Hell Gate). Both are scored directly against Sturgeon's 31-channel Preissmann network in the `v1.6.0` 14-day bakeoff (`C98`).
- **Ecological & recreational layers (`biofilters.toml`, `fishing.toml`, `flood_stages.toml`):** Restoration eastern oyster (`Crassostrea virginica`) reef biofilters (Governors Island / Billion Oyster Project, Soundview Bronx River mouth, Jamaica Bay Head of Bay) run strictly inside the isolated post-hydraulic `BioSideCar` seam (`check_seams.py`: `70` guard words, `0` core violations), alongside striped bass / bluefish tidal-rip advisories and NWS minor/moderate/major coastal flood stages at The Battery, Bergen Point, and Kings Point.
