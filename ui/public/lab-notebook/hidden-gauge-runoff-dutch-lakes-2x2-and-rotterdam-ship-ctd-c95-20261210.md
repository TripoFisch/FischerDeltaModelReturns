# Four-Region Hidden-Gauge NRCS Runoff Benchmark, Dutch Lakes 2x2 Storage-by-Sluice & Storm Pia/Meuse Suite, and August 2022 Rotterdam Moving-Ship CTD Salt-Wedge Transect (C95A-C95C)

[Sturgeon lab notebook](https://tripofisch.com/sturgeon/lab-notebook/hidden-gauge-runoff-dutch-lakes-2x2-and-rotterdam-ship-ctd-c95-20261210.html) · Rivers: connected storage and managed transfers · 2026-12-10 · completed

Tested whether zero-fit rainfall-runoff earns its place when a real tributary gauge is hidden across all four regions (C95A), resolved the Dutch lake-storage and sluice-discharge gap across a 5-part Netherlands operational & severe-weather benchmark on the expanded 62-channel + 11-pool + 10-gate rhine-meuse network (C95B), and scored the frozen 750 m 3-layer Rotterdam salt-wedge solver directly against 3,450 moving-ship CTD observations and 4 simultaneous WUR moorings from the August 1, 2022 SALTISolutions longitudinal survey (C95C). (1) C95A 4-Region Hidden-Gauge Runoff: frozen zero-fit NRCS Curve Number + kinematic-lag routing (fdmr_math.rr_runoff) beat area-scaled neighboring gauges on discharge RMSE across ALL FOUR (4/4) regions — NY Harbor Saddle River 01391500 (14.65 vs 17.84 m3/s, r = 0.640 vs 0.185, peak timing +8 vs +37 h), Columbia East Fork Lewis 14222500 (44.59 vs 51.75 m3/s, r = 0.831 vs 0.702), SF Bay Sonoma Creek 11458500 (8.55 vs 9.75 m3/s, r = 0.905, peak 91.8 vs 111.4 m3/s whereas neighbor gave 55.7 m3/s), and Limburg Meuse tributaries Roer/Geul/Swalm (92.27 vs 135.95 m3/s, storm volume error +2.2% vs +82.5%). (2) C95B Dutch Lakes & Storms: in a clean 2x2 factorial at Kampen on the lower IJssel, neither lake storage alone (bias +0.395 m, RMSE 0.416 m) nor Afsluitdijk sluices alone (bias +0.199 m, RMSE 0.267 m, unphysical 0.598 m lake swing) fixed the +0.384 m v1.5 backwater bias, whereas combining single-counted IJsselmeer/Markermeer/Zwarte Meer/Ketelmeer storage with Stevinsluizen + Lorentzsluizen target-level sluices cut Kampen bias by 88.0% (+0.384 -> +0.046 m), Kampen RMSE by 83.3% (0.408 -> 0.068 m), and IJsselmeer RMSE by 62.7% (0.150 -> 0.056 m); 2-axis wind setup cut Den Oever storm RMSE by 46.7% (0.110 -> 0.058 m) and Ramspol Ketelmeer RMSE by 34.5% (0.197 -> 0.129 m), triggering Balgstuw Ramspol's +0.50 m NAP closure (+0.822 m); Storm Pia (21-22 Dec 2023, Hoek van Holland +3.13 m NAP) triggered Maeslantkering + Hartelkering closure, cutting Maassluis RMSE by 25.8% (0.194 -> 0.144 m), Vlaardingen by 15.1% (0.205 -> 0.174 m), and Rotterdam Boerengat (0.225 -> 0.204 m); during the March 2026 Den Oever sluice outage (266,481 t salt imported), full 1,100 km2 IJsselmeer storage kept blind March 3 Andijk drinking-water intake at 135.5 mg/L (< 150 mg/L safe threshold) whereas v1.5's 6.95 km2 fairway-only model predicted a false 1,200.9 mg/L emergency; and during the catastrophic July 2021 Meuse flood (3,195 m3/s at Eijsden), Maasplassen floodplain storage attenuated Venlo to 2,725 vs 2,849 m3/s observed (RMSE 482.2 vs 571.9 m3/s) and Megen to 2,411 vs 2,328 m3/s (RMSE 604.4 vs 723.7 m3/s). (3) C95C Aug 1, 2022 Moving-Ship CTD Transect: across 3,450 (x, z) samples (19 vertical casts from km -3.9 to +28.5) plus 4 fixed WUR moorings, 3-layer fdmr_py.Layered raised 2D salinity correlation from r = 0.319 (1D) to r = 0.873, cut 2D RMSE from 6.487 to 6.087 psu and vertical-contrast RMSE from 13.29 to 9.42 psu, placed the mean halocline within -0.88 m bias (-6.66 vs -5.79 m NAP, MAE 1.41 m), cut Eemhaven (km 22.1) bottom mooring RMSE by 61.7% (2.64 vs 6.90 psu; mean 11.54 vs 12.72 psu), and placed the S = 10 psu bottom salt-wedge toe within -1.23 km (23.61 vs 24.84 km, where 1D stopped -7.75 km short at 17.09 km).

## Question

Does zero-fit NRCS rainfall-runoff outperform area-scaled neighbor gauges when real gauges are hidden across all four regions, do single-counted lake storage pools and low-tide sluice rules jointly resolve Dutch lake dynamics and severe storms, and does the 3-layer Rotterdam solver reproduce an independent moving-ship 2D (x, z) CTD salt-wedge survey?

## Method

C95A Hidden-Gauge Benchmark: Hid one active gauged tributary in each region (USGS 01391500 Saddle River in NY Harbor, USGS 14222500 East Fork Lewis in Columbia, USGS 11458500 Sonoma Creek in SF Bay, and the 4,460 km2 Roer/Geul/Swalm Limburg increment between Eijsden and Venlo in Rhine-Meuse) and scored frozen NRCS Curve Number + kinematic-lag runoff driven by NOAA/Open-Meteo/KNMI-380 hourly precipitation against area-scaled neighboring gauges.

C95B 5-Part Dutch Lakes & Severe-Weather Suite: Ran a 2x2 factorial (lake storage off/on x Afsluitdijk target-level sluices off/on) at Kampen and IJsselmeer; tested 1-compartment vs 2-axis KNMI wind-tilted IJsselmeer setup during Dec 2023 - Jan 2024 gales (16.0 m/s) across Den Oever, Kornwerderzand, Lemmer, Lelystad, and Ramspol; ran Storm Pia (21-22 Dec 2023) with Maeslantkering + Hartelkering active vs open counterfactual; replayed the March 2026 Den Oever sluice saltwater intrusion out to blind Andijk; and simulated the July 2021 Meuse record flood (3,195 m3/s Eijsden) with and without Maasplassen floodplain storage.

C95C Moving-Ship CTD Salt-Wedge Evaluation: Ran the frozen 750 m 3-layer Rotterdam solver across July-August 2022 and sampled its evolving layer elevations and salinities at the exact UTC timestamps, distances (-3.89 to +28.45 km from Hoek van Holland), and depths of all 3,450 CTD points (19 vertical casts) and 4 fixed WUR moorings (Maeslantkering, Nieuwe Maas, Eemhaven, Portland) from the WUR SALTISolutions 4TU.ResearchData archive.

## Measured

Hourly/15-min USGS discharge at 01391500, 14222500, and 11458500; Rijkswaterstaat stage, discharge, and chloride at Kampen, Den Oever, Kornwerderzand, Lemmer, Lelystad, Ramspol, Hoek van Holland, Maassluis, Vlaardingen, Rotterdam Boerengat, Dordrecht, Andijk, Eijsden, Venlo, and Megen; KNMI hourly wind and Maastricht (380) rainfall; and 3,450 shipborne CTD salinity/depth measurements plus 4 multi-depth WUR moorings on August 1, 2022.

## Results

4-Region Hidden-Gauge Runoff (C95A): Frozen NRCS runoff beat area-scaled neighbor gauges in 4/4 watersheds: Saddle River RMSE 14.65 vs 17.84 m3/s (r = 0.640 vs 0.185, peak lag +8 vs +37 h against regulated Passaic), East Fork Lewis 44.59 vs 51.75 m3/s (r = 0.831 vs 0.702, lag +27 vs -44 h), Sonoma Creek 8.55 vs 9.75 m3/s (r = 0.905, peak 91.8 vs 111.4 m3/s observed vs 55.7 m3/s from damped Napa neighbor), and Limburg Meuse increment 92.27 vs 135.95 m3/s (+2.2% storm volume error vs +82.5% overprediction from Ardennes scaling).

Dutch Lakes 2x2, Storm Pia Maeslantkering, Den Oever-Andijk & July 2021 Meuse (C95B): Joint lake pools + Afsluitdijk sluices (arm_11) dropped Kampen RMSE from 0.408 to 0.068 m (-83.3%, bias +0.384 -> +0.046 m) and IJsselmeer RMSE from 0.150 to 0.056 m (-62.7%). Wind tilt cut Den Oever RMSE by 46.7% (0.110 -> 0.058 m) and Ramspol Ketelmeer RMSE by 34.5% (0.197 -> 0.129 m, triggering Balgstuw Ramspol closure at +0.822 m NAP). Closing Maeslantkering during Storm Pia lowered modeled Rotterdam surge by 0.933 m (+2.770 open -> +1.837 active vs +2.440 m observed during real 2-hour sector-gate sinking) and cut Maassluis/Vlaardingen/Rotterdam RMSEs to 0.144/0.174/0.204 m. Full 1,100 km2 IJsselmeer dilution kept blind March 3 Andijk chloride at 135.5 mg/L (< 150 mg/L limit vs 1,200.9 mg/L without lake pool), and floodplain storage cut July 2021 Meuse RMSE at Venlo (571.9 -> 482.2 m3/s) and Megen (723.7 -> 604.4 m3/s).

August 1, 2022 Moving-Ship CTD Salt-Wedge Survey (C95C): Frozen 3-layer Rotterdam scored r = 0.873 across all 3,450 (x, z) CTD points (vs 1D r = 0.319; 2D RMSE 6.087 vs 6.487 psu), cut 19-cast vertical contrast RMSE from 13.29 to 9.42 psu, predicted mean halocline elevation at -6.66 vs -5.79 m NAP observed (MAE 1.41 m), cut simultaneous WUR Eemhaven bottom RMSE from 6.90 to 2.64 psu (Portland mid-depth 4.17 -> 2.51 psu; Maeslantkering top 10.65 -> 4.72 psu), and placed the S = 10 psu wedge toe at 23.61 km vs 24.84 km observed (-1.23 km error vs -7.75 km in 1D).

## Physics

Whole-lake mass balance dV/dt = A_lake * deta/dt = Q_in - Q_sluice(eta_lake, eta_sea) requires both the true 1,100 km2 / 700 km2 / 17 km2 surface capacitance A_lake and elevation/tide-gated gravity sluice conductance Q_sluice = C_d * W * max(0, eta_in - sill) * sqrt(2 g (eta_in - eta_sea)); omitting A_lake causes 100x excessive stage swings and 9x excess chloride concentration, while omitting Q_sluice traps river inflow behind a false backwater step. Along the Nieuwe Waterweg, gravitational circulation in the 3-layer Boussinesq solver carries a dense bottom wedge 6.5 km farther inland than depth-averaged 1D dispersion.

## Prediction

Zero-fit NRCS CN runoff improved tributary RMSE in 4/4 hidden-gauge tests; combining Dutch lake pools and Afsluitdijk target-level sluices cut Kampen stage RMSE by 83.3% (0.408 -> 0.068 m) and eliminated a 1,201 mg/L false Andijk drinking-water alarm; and the frozen 3-layer Rotterdam solver matched the Aug 2022 WUR ship-survey 2D salt field at r = 0.873 (vs 1D r = 0.319) and 10 psu wedge-toe length within 1.23 km.

## Decision

Promote the 62-channel + 11-pool + 10-gate rhine-meuse topology (with single-counted 1,100 km2 IJsselmeer, 700 km2 Markermeer, 17 km2 Zwarte Meer, TOP10NL Ketelmeer, Stevinsluizen, Lorentzsluizen, Balgstuw Ramspol, and Maeslantkering/Hartelkering), zero-fit NRCS incremental tributary runoff, and the frozen 750 m 3-layer Rotterdam configuration into Release v1.6.0.

## Limitations

Steady two-axis hydrostatic wind tilt improves Den Oever (-46.7%) and Ramspol (-34.5%) but over-tilts eastern/southern shallow corners at Kornwerderzand and Lemmer because dynamic 2D Coriolis seiche sloshing across the 1,100 km2 basin is not resolved by an instantaneous equilibrium tilt plane.

Instantaneous threshold shutoff of Maeslantkering underpredicts Rotterdam Boerengat's exact Storm Pia peak (+1.84 vs +2.44 m NAP observed, +2.77 m open) because the real barrier's two 210 m floating trusses take ~2 hours of ballasting to sink onto the -17 m sill while flood water continues entering.

## Reproduction

Inspect run_c95a_hidden_gauge_tributary_runoff.py, run_c95b_dutch_lakes_and_storms.py, run_c95c_rotterdam_aug2022_ship_ctd_transect.py, and their JSON receipts under tools/validation/v160_completeness_and_severe_weather_20261210/evidence/.

## Record history

- 2026-12-10 · Completed C95A 4-region hidden-gauge runoff test, C95B Dutch lakes 2x2 & severe-weather suite, and C95C August 2022 Rotterdam moving-ship CTD salt-wedge validation.

[Evidence and original files](https://tripofisch.com/sturgeon/lab-notebook/hidden-gauge-runoff-dutch-lakes-2x2-and-rotterdam-ship-ctd-c95-20261210.html#evidence) · [Record](https://tripofisch.com/sturgeon/lab-notebook/records/hidden-gauge-runoff-dutch-lakes-2x2-and-rotterdam-ship-ctd-c95-20261210.json)
