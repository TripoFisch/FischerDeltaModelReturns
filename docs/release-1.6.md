# Sturgeon 1.6.0 — Release Notes, Live Region #4 (New York Harbor), Four-Region Geographic Completeness, Historical Severe-Weather Suite & The 14-Day All-Four-Regions Scorecard

Sturgeon **1.6.0** (`v1.6.0`) is the tagged **Four-Region Geographic Completeness, Live Region #4 (`New York Harbor`), Historical Severe-Weather & 14-Day All-Shipping-Regions Bakeoff Release**, rolling up 4 new Official Lab Notebook studies (`#53–#56`, covering `C93–C98`; **56 Official Lab Notebook entries across `E1` + `C1–C98`**) while preserving Releases **[`v1.3.0`](release-1.3.md)** (`99634e0f02f2f0bf7826b99aac84d6981d0d2297`), **[`v1.4.0`](release-1.4.md)** (`74ef00c207c5359f96f5862b786512f76c3ae500`), and **[`v1.5.0`](release-1.5.md)** (`e7f9698e77f716e3d3fb92c3e979879184fd2361`) permanently immutable.

**Live maps & public pages (4 live watersheds):** [Sturgeon Home & 14-Day Scorecard](https://tripofisch.com/sturgeon/) · [**#4 New York Harbor (31 Channels)**](https://tripofisch.com/sturgeon/ny-harbor/) · [San Francisco Bay-Delta](https://tripofisch.com/sturgeon/bay-delta/) · [Columbia River (55 Channels)](https://tripofisch.com/sturgeon/columbia/) · [Rhine-Meuse & Dutch Lakes (62 Channels)](https://tripofisch.com/sturgeon/rhine-meuse/) · [Public Release Notes](https://tripofisch.com/sturgeon/release-notes/) · [Official Lab Notebook](https://tripofisch.com/sturgeon/lab-notebook/)

---

## 1. Tied 14-Day Bakeoff Math & Data (`C98`, `v1.6.0` vs Reality, Incumbent `v1.5.0`/`v1.4.0` & Agency Models)

- **Immutable historical tags preserved untouched:**
  - `v1.3.0`: `99634e0f02f2f0bf7826b99aac84d6981d0d2297` ([`docs/release-1.3.md`](release-1.3.md), [`C34`](https://tripofisch.com/sturgeon/lab-notebook/grand-last14days-all-published-regions-c34-20261208.html))
  - `v1.4.0`: `74ef00c207c5359f96f5862b786512f76c3ae500` ([`docs/release-1.4.md`](release-1.4.md), [`C82`](https://tripofisch.com/sturgeon/lab-notebook/grand-frozen-v140-last14days-all-shipping-regions-bakeoff-c82-20261209.html))
  - `v1.5.0`: `e7f9698e77f716e3d3fb92c3e979879184fd2361` ([`docs/release-1.5.md`](release-1.5.md), [`C92`](https://tripofisch.com/sturgeon/lab-notebook/grand-frozen-v150-last14days-all-regions-bakeoff-and-networks-c92-20261209.html))
- **Bakeoff window:** `2026-11-23T00:00:00Z` to `2026-12-07T00:00:00Z` (`14.0 days`, `48 h` spin-up from `2026-11-21`), paired with **four sealed multi-region extreme & calm holdouts (`C97`)** (`Nov 2021` Columbia Atmospheric River, `Jan 2023` California 9-AR siege, `Nov 2023` Netherlands Storm Ciarán, and `Apr 2026` 4-region ordinary fortnight) plus **nine discriminating field & severe-weather campaigns (`C93–C96`)** (`Aug 2018` Suisun `SMSCG` gate intervention, `2013` USGS Columbia GPS drifters, 4-region hidden-gauge NRCS runoff, Dutch Kampen 2×2 / wind-tilt / Storm Pia `Maeslantkering` / `Den Oever–Andijk` / `Jul 2021` Meuse flood, `Aug 2022` WUR moving-ship CTD salt-wedge transect, `2010–2012` Vancouver Lake `SIR 2014-5201` budget, `1996 vs 1997` Columbia flood confluence reversal & Dairy Creek bracket, `2017` Yolo Bypass & North/South SF Bay plumes, and `2012` Hurricane Sandy two-signal test).
- **Canonical `v1.6.0` Lab Notebook pages:**
  - [`grand-frozen-v160-last14days-all-4-regions-bakeoff-and-holdouts-c97-c98-20261210`](https://tripofisch.com/sturgeon/lab-notebook/grand-frozen-v160-last14days-all-4-regions-bakeoff-and-holdouts-c97-c98-20261210.html) (`#56`)
  - [`us-and-ny-harbor-severe-events-vancouver-lake-sandy-and-1996-1997-c96-20261210`](https://tripofisch.com/sturgeon/lab-notebook/us-and-ny-harbor-severe-events-vancouver-lake-sandy-and-1996-1997-c96-20261210.html) (`#55`)
  - [`hidden-gauge-runoff-dutch-lakes-2x2-and-rotterdam-ship-ctd-c95-20261210`](https://tripofisch.com/sturgeon/lab-notebook/hidden-gauge-runoff-dutch-lakes-2x2-and-rotterdam-ship-ctd-c95-20261210.html) (`#54`)
  - [`geographic-completeness-tracer-plumbing-smscg-and-columbia-drifters-c93-c94-20261210`](https://tripofisch.com/sturgeon/lab-notebook/geographic-completeness-tracer-plumbing-smscg-and-columbia-drifters-c93-c94-20261210.html) (`#53`)
- **Committed receipts:** `tools/validation/v160_completeness_and_severe_weather_20261210/evidence/`
- **Frozen `v1.6.0` SHA-256 kernel & network fingerprints (`C98`):**
  - `crates/fdmr-math/src/layered.rs`: `09d811245987741bbdc4f60667f5c1b0fd8e9fab64d3c3fdecaa05adfa4549b3`
  - `crates/fdmr-math/src/waves.rs`: `55ee30002f45f5ba7cc8b3ba8f27c773849f059fc31be827bf7ae2d68a4134fd`
  - `crates/fdmr-math/src/biology.rs`: `1f5a866b7910891cd9029fb9277b64408b5313b4831c9ccfc58bfcc6da74cde6`
  - `crates/fdmr-math/src/ice.rs`: `c2ca85f7b9cc346756cab6ecaf8bd8a7b3f340a7071c16cc1a429448273e12e9`
  - `crates/fdmr-math/src/thermal.rs`: `3eb35774a2a220f79e458e4a32593a02bbb4c98a5aad101f3e5e07f6283ff004`
  - `crates/fdmr-math/src/sediment.rs`: `6a60afc79495a1bef2077b820c71e56bf5f6e5fd6d88bc15e3e1d6e8b68548d3`
  - `crates/fdmr-py/src/lib.rs`: `187319bea3f7a8e2c7acf8955b6dbe7a2292392c535623759330e58b1520eaf4`
  - `python/fdmr_plugins/transport/shoal.py`: `6a3f7fce644e45814b4bfe9296db018739d92708b2a9c76ae4b739ef07d2d4c6`
  - `python/fdmr_plugins/open_network/__init__.py`: `860b45fc00f97801faf3ac324dc2d26986217803cd8ea293aacac52fa2df941a`
  - `python/fdmr_plugins/open_network/rules.py`: `4101be417ede3ab5de39fa328d6f2513b922289657f0fc49701a5118c353bfb2`
  - `python/fdmr_runner/network_build.py`: `a9bfb378b105e46ea16f2206cae4dabbe6d9dd59f13bdc29a11b9651c1367ed4`
  - `python/fdmr_runner/network_run.py`: `1d4e93121dd2ff5d834d8c7eb97d5c8787a71810335f6fef8df119bdc298b7f2`
  - `regions/sf-bay-delta/region.toml`: `530edf65856114e73e99b455eb2c395c57ebb617153169bf0bad259ab8b38470`
  - `regions/columbia/tidal.toml`: `ba17a9f2ee1f30c29e65d630b435c9c430d43bf9642bcff59a9c28b4c97d810c`
  - `regions/rhine-meuse/tidal.toml`: `8df8da9397a5db705b79877a610ff181a73572ccd779140f35913d17156b74c1`
  - `regions/ny-harbor/tidal.toml`: `852f2c890ff95a30f08ee43a2bb03fa2cda1cb2ab6e2ee1c4abd5660d72dbdd7`

---

## 2. Release `v1.6.0` 14-Day All-Four-Regions Bakeoff Scorecard (`v1.6.0` vs Reality, Incumbent `v1.5.0`/`v1.4.0` & Agency Models)

| Region & Physical Benchmark (14-Day Window vs Reality) | External Agency / Competing Model | Incumbent `v1.5.0` (`v1.4.0`) | **Release `v1.6.0` (`C98`)** | Out-of-Sample Field & Severe-Weather Proof (`C94–C97`) |
| --- | --- | --- | --- | --- |
| **#4 New York Harbor · 31-Ch + 4-Pool Braided Straits & Currents** (`8518750 The Battery` held out; `n06010 Kill Van Kull` ADCP; `1.95 s`) | NOAA Harmonics: **`0.2340 m`** centered (**`0.3016 m`** level RMSE) | New live region in `v1.6.0` | **`0.0922 m` centered (`-60.6%` vs Harmonics)** · **`0.1106 m` level (`-63.3%`)** · HW timing `14.6 min`; **Kill Van Kull ADCP `r = 0.9451`** (`0.288 m/s`, `3,476` pts) | **Hurricane Sandy (`C96D`)**: blind outer-forced `r = 0.979` Battery, `0.970` Bergen Pt, **`0.989` Kings Pt (`0.0 min` crest err at `02:06 UTC`, surge leads crest `108 min`)**; Apr 2026 holdout `0.123 m`; Brooklyn Bridge `6 h` reversal |
| **SF Bay-Delta · 5-Station Salinity, Suisun `SMSCG` Gates, Tides & Waves** (`Benicia`, `MAL`, `ANH`, `JER`, `EMM`; `BDL`; `Richmond`; `SF Bar`) | DSM2-style 1D **`3,280.1 uS/cm`**; 3D **NOAA SFBOFS `0.0581 m`** (Rich.); Open-gates `BDL` **`7,247.9 uS/cm`** | **`2,249.2 uS/cm`** (`2,856.5` `v1.4.0`); Rich. **`0.0362 m`**; SF Bar **`0.3426 m`**; Mud **`14.12 NTU`** | **`2,249.2 uS/cm` (`-31.4%` vs 1D)**; **Richmond `0.0362 m` (`-37.7%` vs 3D SFBOFS)**; **Suisun `BDL` `3,340.8 uS/cm` (`-53.9%`, `r = 0.832`)** | **Aug 2018 DWR `SMSCG` (`C94B`)**: pumped `68.3 m3/s` (vs DWR `45–74 m3/s`), `-29%..-60%` EC RMSE at 4 gauges; **2017 North/South Bay (`C96C`)**: `+1.46 psu` South Bay plume saved; Apr 2026 Rich. `0.0613 m` |
| **Columbia River · 55-Ch + 4-Pool + 2-Culvert Flows, Tides, Temp & Waves** (`14246900 Pt Westward`, `14144700 Vancouver`, 4 NOAA gauges, `Dodson -> Longview`, `n = 0.026`) | Live 3D **NOAA SSCOFS**: `0.139 / 0.152 / 0.135 / 0.150 m`; Air temp `1.494 °C`; Buoy `0.558 m` | `34` ch: Pt Westward **`2,274.0 m3/s`** (`18,106` `v1.4.0`), Vanc. **`425.9`**, HW timing `96 / 64 min`, `0.133–0.150 m`; Temp **`0.254 °C`** | **Pt Westward `1,952.0 m3/s` (`-14.2%` vs `v1.5.0`, `-89.2%` vs `v1.4.0`, `r = 0.940`)** · **Vanc. `399.9 m3/s` (`r = 0.892`)** · **Kalama/St Helens HW timing `15.6 / 17.4 min`** (`0.157 / 0.152 / 0.146 / 0.168 m`); Temp **`0.254 °C`** | **2013 USGS GPS Drifters (`C94C`)**: **`+86.2%` 3-h skill** (`1,256 vs 9,112 m`), `11.7 min` bar MAE; **1996 vs 1997 Flood Reversal (`C96B`)**: `-0.75%` 1996 peak (`24,282 m3/s`) & 1997 `-1,078 m3/s` Willamette reversal; **Nov 2021 AR (`C97`)**: `1,491 m3/s`; **Apr 2026**: `1,202 m3/s` (`r = 0.952`) |
| **Rhine-Meuse · 62-Ch + 11-Pool + 10-Gate Dutch Lakes & 3-Layer Rotterdam** (`1,100 km2` IJsselmeer, `700 km2` Markermeer, `17 km2` Zwarte Meer, `Afsluitdijk`, `7.3 s / 91.9 s`) | SOBEK-style 1D **`556.5 mg/L`**; Ship CTD 1D **`r = 0.319`** (`10 psu` toe `-7.75 km` err) | `47` ch (no lake pools): core **`0.0671 m`** mean (`0.0479` med), Kampen **`+0.384 m`** bias, Andijk false **`1,201 mg/L`**; 3-L **`412.0 mg/L`** | **3-L `412.0 mg/L` (`-26.0%` vs 1D)**; **Core tide `0.0696 m` (`0.0025 m` delta; Maassluis `0.045`, Spijk. `0.043 m`)**; **Lelystad `0.044 m` (`+0.011 m` bias)**, Den Oever `0.083 m`, **Kampen `-83.3%` in 2×2 (`0.068 m`)** | **Aug 2022 WUR Ship CTD (`3,450` pts, `C95C`)**: **`r = 0.873`** (vs 1D `0.319`), halocline `-0.88 m`, **`10 psu` toe `-1.23 km`**, Eemhaven `-61.7%`; **Andijk `<150 mg/L` safe (`135.5 mg/L`)**; **Storm Pia Maeslantkering** `-25.8%`; **Jul 2021 Meuse** (`3,195 m3/s`); **Storm Ciarán (`C97`)** `0.039–0.075 m` |

---

## 3. Where `v1.6.0` Won — and WHY (In Plain English)

1. **New Live Region `#4 · New York Harbor` (`regions/ny-harbor/`, `C94A, C96D, C97, C98`):**
   - *Why it beats NOAA Operational Harmonics by 60.6–63.3% at The Battery:* Astronomical tide tables ignore non-tidal coastal storm surge entering Sandy Hook and western Long Island Sound as well as Hudson River freshets from Troy. Solving the 31-channel + 4-pool braided Preissmann network across the East River, Harlem River, Governors Island/Buttermilk split, Kill Van Kull, Arthur Kill, Newark Bay, Jamaica Bay, and the 248 km tidal Hudson in `1.95 s` cut 14-day Battery stage error from `0.3016 m` to **`0.1106 m`** (`0.0922 m` centered) and tracked 3,476 Kill Van Kull ADCP current measurements at **`r = 0.9451`**.
   - *Why two particles dropped 6 hours apart at the Brooklyn Bridge go to different seas — and Hurricane Sandy's two physical signals:* Because the East River is a hydraulic tidal strait driven by the phase difference between Upper NY Bay and Long Island Sound, a Brooklyn Bridge release at `t0` travels north past Corlears Hook and Hell Gate toward Long Island Sound while one released at `t0 + 6 h` travels south into Upper NY Bay (`C94A`). During **Hurricane Sandy (`C96D`)** — excluding destroyed `Sandy Hook 8531680` (`23:36 UTC`) and strictly labeling `BOUNDARY` vs `PREDICTED` gauges — blind outer-forced Arm 1 nailed Kings Point's `02:06 UTC` Oct 30 crest to **`0.0 min` (`r = 0.9894`)**, predicted Kings Point cresting after The Battery/Bergen Point, and reproduced Kings Point's non-tidal surge peaking hours before total water level (`108 min` lead modeled, `186 min` observed).
2. **Measurable Geographic Completeness (`0.0 km²` Double-Counting) & Dutch Lakes + Sluices (`C94A, C95B`):**
   - *Why neither lake storage alone nor sluices alone worked at Kampen:* In `v1.5.0`, IJsselmeer (`1,100 km²`) and Markermeer (`700 km²`) were represented only by `7–10 km²` navigation fairways without Afsluitdijk low-tide gravity sluices (`Stevinsluizen`, `Lorentzsluizen`). Our `2 × 2` Kampen factorial (`C95B`) proved that adding storage without sluices left Kampen `+0.395 m` too high, and adding sluices without lake storage caused wild `0.598 m` lake swings (`0.267 m` RMSE), whereas **combining single-counted lake pools (`fairway + net_pool = 1,100.000 / 700.000 / 17.000 km²`) + target-level low-tide sluices cut Kampen bias by `-88.0%` (`+0.384 -> +0.046 m`) and RMSE by `-83.3%` (`0.408 -> 0.068 m`)** — and prevented a false **`1,200.9 mg/L` Andijk drinking-water emergency (`135.5 mg/L` true dilution < `150 mg/L` limit)**!
3. **Discriminating Field Proofs: Real Suisun Gate Operations (`C94B`), 2013 USGS GPS Drifters (`C94C`), 4-Region Hidden-Gauge Runoff (`C95A`), and 3,450-Point Moving-Ship CTD (`C95C`):**
   - Operating Montezuma Slough's radial gates on DWR's August 2018 schedule pumped **`68.27 m³/s`** (`212.3 Mm³`) of freshwater into Suisun Marsh (matching DWR's `45–74 m³/s`) and cut Belden's Landing (`BDL`) EC RMSE by **`-53.9%` (`7,247.9 -> 3,340.8 uS/cm`, `r = -0.099 -> +0.832`)**.
   - Replaying 15 real 2013 USGS Columbia Mouth GPS drifter tracks cut 3-hour along-channel drift error by **`-86.2%` (`9,112 -> 1,256 m`, `11.7 min` bar-crossing MAE)**.
   - Zero-fit NRCS Curve Number runoff beat area-scaled neighbor gauges in **`4/4` hidden-gauge tests** across all four regions (`C95A`).
   - Against 3,450 shipborne `(x, z)` CTD points on the Nieuwe Waterweg (`C95C`), frozen 3-layer Rotterdam raised 2D correlation from **`r = 0.319` (1D) to `r = 0.873`**, placed the halocline within `-0.88 m`, and placed the `10 psu` bottom wedge toe within **`-1.23 km`** (vs `-7.75 km` in 1D).

---

## 4. Where Honest Limits Remain in `v1.6.0` — and WHY

1. **Columbia Lateral-Prism Phase-vs-Amplitude Tradeoff Under Un-Retuned `n = 0.026`:** Attaching `73.2 km²` of single-counted intertidal/lake storage (`Baker Bay`, `Youngs Bay`, `Sturgeon Lake`, `Vancouver Lake`) with zero Columbia-fitted parameters slashed upper-estuary high-water timing error from `96 & 64 min` down to **`15.6 & 17.4 min`** and improved held-out Port Westward (`1,952 m³/s`) and Vancouver (`399.9 m³/s`) discharges, while modestly damping tidal range (`0.157, 0.152, 0.146, 0.168 m` vs 3D SSCOFS `0.139, 0.152, 0.135, 0.150 m`).
2. **2D Shelf Apex Wind Funneling During Hurricane Sandy & Maeslantkering 2-Hour Gate-Sinking Duration:** Extrapolating Sandy Hook's post-destruction (`23:36 UTC`) entrance stage linearly from Atlantic City and Montauk without a 2D NY Bight shelf mesh underpredicts local Apex corner wind setup by `~0.45 m` at peak landfall; and instantaneous threshold shutoff of `Maeslantkering` during Storm Pia gives `+1.84 m` vs `+2.44 m NAP` observed (`+2.77 m` open) because real ballasted truss sinking takes `~2 hours`.
3. **1D Strait Bend-Jetting & Sub-1-Hour Jetty Eddies:** 1D cross-section-mean currents miss `<1 h` 2D jetty-tip eddies at the Columbia Bar (`C94C`) and Bergen Point bend-jetting peak surface speeds in Kill Van Kull (`0.23 vs 0.49 m/s` RMS despite `r = 0.9451` phase tracking).

## Licence

The software is GPL-3.0-or-later, the written content is CC BY 4.0, and data keep their own terms ([references](references.md)).
