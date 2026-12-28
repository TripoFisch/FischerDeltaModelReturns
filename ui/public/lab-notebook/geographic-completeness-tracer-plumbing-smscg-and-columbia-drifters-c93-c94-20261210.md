# Machine-Checked Four-Region Geographic Completeness Ledger, Seaward TVD Sign Repair, Passive Tracer Plumbing Audit, August 2018 Suisun Gate Replay, and 2013 Columbia Mouth GPS Drifters (C93-C94)

[Sturgeon lab notebook](https://tripofisch.com/sturgeon/lab-notebook/geographic-completeness-tracer-plumbing-smscg-and-columbia-drifters-c93-c94-20261210.html) · Bay and coastal interfaces · 2026-12-10 · completed

Made geographic completeness and water/tracer accounting machine-checked model invariants across all four live shipping regions (sf-bay-delta, rhine-meuse, columbia, and new Region #4 ny-harbor), repaired the seaward Sweby Minmod TVD deferred-correction sign in TransientBranchedSalinity1D (C93), and executed three independent plumbing, operational-intervention, and Lagrangian particle field tests (C94A-C94C). (1) Machine-checked Completeness Ledger: enforced Rule 1 (zero double-counted watershed runoff across nested gauges, double_counted_watershed_km2 = 0.0) and Rule 2 (zero double-counted open-water storage by subtracting modeled 1D channel water-surface area from every attached lake, bay, and marsh pool so fairway_km2 + net_pool_km2 matches authoritative whole-waterbody footprints to <= 0.001 km2: IJsselmeer 138.139 + 961.861 = 1,100.000 km2, Markermeer 7.249 + 692.751 = 700.000 km2, Zwarte Meer 1.288 + 15.712 = 17.000 km2 RWS open water rather than 52 km2 floodplain, Ketelmeer 5.496 km2 net from PDOK TOP10NL water polygons, Vancouver Lake 2.892 + 7.608 = 10.500 km2, Sturgeon Lake 1.264 + 11.736 = 13.000 km2, Baker Bay 44.000 km2, Youngs Bay 19.500 km2, Jamaica Bay 51.000 km2, Newark Bay 15.800 km2), placed Skipanon River directly on the Columbia mainstem at Warrenton, separated North Bay (Napa/Sonoma/Petaluma -> San Pablo Bay) from South Bay (Alameda/Guadalupe -> South SF Bay) inflows, and added bed_max in network_build.py to reject subaerial bridge-deck and unpenetrated LiDAR water-surface DEM spikes. (2) C93 Seaward TVD Sign Fix: orienting f_anti = +0.5 * |qf| * (1 - CFL) * phi * (S_land - S_sea) for both flood and ebb eliminated an accidental seaward-flow sign flip in C88, demonstrating across 5 climates how numerical upwind diffusion (~0.5 * |u| * dx) previously substituted for explicit longitudinal dispersion K(x) (k_scale = 0.70, g = 0.25 achieving 2,191.7 uS/cm 1st-order vs 2,630.6 uS/cm true 2nd-order TVD on Nov 2026 and 240.9 uS/cm on Feb 2024). (3) C94A Permanent Per-Connection Tracer Audit: conserved passive tracer mass to 1.398e-13 across all 4 regions, confirmed 0.0 kg leakage across closed Balgstuw Ramspol, closed 1996-2018 Dairy Creek (vs 11.69 kg inward flushing post-Nov 2018), and closed SMSCG, verified Skipanon -> warrenton-mouth, Alameda/Guadalupe 80.96% South Bay vs 0.11% Suisun, Napa/Sonoma 58.22% San Pablo Bay, and demonstrated the Brooklyn Bridge 6-hour-apart particle pair (t0 -> Corlears Hook/Long Island Sound vs t0 + 6 h -> St George/Upper NY Bay). (4) C94B August 2018 Suisun Marsh SMSCG Replay: operating Montezuma Slough tidal radial gates on DWR's Aug 2 - Sep 7, 2018 log pumped 68.27 m3/s (212.34 Mm3, matching DWR's published 45-74 m3/s range) east-to-west and cut Belden's Landing (BDL) 15-min EC RMSE by 53.9% (7,247.9 -> 3,340.8 uS/cm, r = -0.099 -> +0.832), NSL by 59.9% (3,772.5 -> 1,510.9 uS/cm, r = 0.707), MSL by 44.4%, and HUN by 29.4%. (5) C94C 2013 USGS Columbia Mouth GPS Drifters (CMGDS 41047): across 4 independent deployments (15 GPS tracks), Sturgeon achieved 11.7 min mouth-crossing MAE, 67% correct North/South exit side, and 1,256.4 m 3-hour along-channel MAE vs 9,112.2 m velocity persistence (+86.2% skill gain; 1,387.5 vs 2,349.8 m cross-channel), while identifying <1 h sub-grid jetty-eddy shear limits (1,601.0 vs 382.4 m at 1 h).

## Question

Can we enforce single-counted watershed runoff and single-counted lake/bay/marsh storage across all four shipping regions, repair the seaward TVD directional sign, and prove with passive tracers, a real California DWR gate operation, and real USGS GPS drifters that water and particles travel through the right connections at the right times?

## Method

Built check_completeness.py and python/tests/test_hydrographic_completeness.py to audit all four regions against authoritative hydrography (Rijkswaterstaat Vaarwegenoverzicht, Kadaster PDOK TOP10NL, USGS NHDPlus & SIR 2014-5201, NOAA NCEI CUDEM, and CNRA/DWR Suisun Marsh), subtracting exact integrated 1D fairway surface area from every attached [[pools]] entry and verifying zero nested parent/child inflow gauge pairs.

Added apply_bed_max() to python/fdmr_runner/network_build.py so narrow urban/coastal channels crossed by low bridges or unpenetrated subaerial LiDAR water surfaces (Harlem, Passaic, Hackensack, Bronx, Chinook, Skipanon, Vancouver Flushing Channel, Gilbert River, Oosterschelde flats) inherit valid underwater CUDEM cross-sections and run cleanly through spring low tides.

Corrected the seaward-flow antidiffusive flux sign in python/fdmr_plugins/transport/shoal.py (C93) and ran a 6-arm, 5-climate factorial comparing repaired 2nd-order Minmod TVD against matched 1st-order donor upwind across k_scale in {0.30, 0.50, 0.70}.

Executed C94A per-connection passive tracer releases across all 4 regions (promoted into CI as python/tests/test_tracer_plumbing_audit.py), C94B 3-arm replay of DWR's Aug 2 - Sep 7, 2018 Montezuma Slough Salinity Control Gates operation (Arm A dated tidal gating, Arm A0 misplaced lumped marsh at BDL, Arm B open-gates counterfactual) against 15-min CDEC/DWR MSL, NSL, BDL, and HUN conductivity, and C94C Lagrangian replay of 15 USGS MCR13 GPS drifter tracks (CMGDS 41047) across 4 May-June 2013 Columbia River Mouth deployments.

## Measured

Authoritative whole-waterbody surface areas (IJsselmeer 1,100 km2, Markermeer 700 km2, Zwarte Meer 17 km2, Vancouver Lake 10.5 km2, Sturgeon Lake 13.0 km2, Baker Bay 44.0 km2, Youngs Bay 19.5 km2, Jamaica Bay 51.0 km2, Newark Bay 15.8 km2), 5-climate California salinity (Nov 2026, Oct 2023, Sep 2022, Feb 2024, Jun 2023), 5,022-5,665 quarter-hour EC observations at 4 Suisun Marsh gauges (Jul 28 - Sep 25, 2018) plus DWR's published 45-74 m3/s SMSCG net pumping range, and 15 high-rate GPS drifter trajectories from USGS Data Series 2013-637-FA.

## Results

Completeness & Tracer Audit (C94A): All 4 regions passed Rule 1 and Rule 2 with 0.0 km2 double-counted watershed or open-water storage and 1.398e-13 maximum global tracer mass residual. Skipanon tracer exited directly at warrenton-mouth; closed Dairy Creek (1996-Nov 2018), closed Balgstuw Ramspol (+0.50 m NAP), and closed SMSCG transmitted 0.0 kg while reopened post-2018 Dairy Creek flushed 11.69 kg into Sturgeon Lake; Alameda/Guadalupe delivered 80.96% to South Bay (0.11% Suisun) while Napa/Sonoma delivered 58.22% to San Pablo Bay; and two particles dropped 6 hours apart under the Brooklyn Bridge traveled in opposite directions (t0 northward via Corlears Hook toward Hell Gate/Long Island Sound; t0 + 6 h southward via St George into Upper NY Bay).

August 2018 Suisun Marsh SMSCG Operation (C94B): Dated ebb-open/flood-closed SMSCG operation pumped 68.27 m3/s (2,411 cfs, 212.34 million m3 over 36 days, squarely inside DWR's 45-74 m3/s field estimate) vs -1.56 m3/s with open gates, reducing Belden's Landing (BDL) 15-min EC RMSE from 7,247.9 (open) and 7,150.5 (misplaced lumped marsh) to 3,340.8 uS/cm (-53.9%, r jumping from -0.099 to +0.832), National Steel (NSL) from 3,772.5 to 1,510.9 uS/cm (-59.9%, r = 0.707), Montezuma Slough head (MSL) from 2,999.2 to 1,667.6 uS/cm (-44.4%), and Hunter Cut (HUN) from 4,828.6 to 3,409.1 uS/cm (-29.4%), while cutting Potamocorbula osmotic active-filtration fraction at NSL from 0.993 to 0.642.

2013 USGS Columbia Mouth GPS Drifters & C93 TVD Sign Audit (C94C, C93): Deployment-grouped 3-hour along-channel error fell from 9,112.2 m (initial-velocity persistence) to 1,256.4 m (+86.2% skill gain) and 3-hour cross-channel error fell from 2,349.8 to 1,387.5 m, with 11.7 min bar-crossing timing MAE and 67% correct North/South jetty exit side. In C93, fixing the seaward TVD flux sign improved Oct 2023 4-inland RMSE from 1,560.4 to 1,209.7 uS/cm at k_scale = 0.30 and achieved 240.9 uS/cm on Feb 2024 at k_scale = 0.70, quantifying the exact numerical-diffusion budget previously contributed by seaward 1st-order fallback.

## Physics

Hydrographic mass conservation requires both local solver conservation and topological completeness: (a) every m2 of watershed contributes runoff once and every m2 of lake/marsh surface belongs to either a 1D channel or an off-channel storage pool (dV/deta = A_pool = A_total - A_fairway); (b) on a face oriented (i_sea -> i_land) with ds_face = S_land - S_sea, the Sweby Minmod antidiffusive correction f_anti = +0.5 * |Q_f| * (1 - CFL) * phi * ds_face carries the same positive sign on both flood and ebb; and (c) asymmetric tidal-culvert and radial-gate rectification pumps net directional volume integral(Q_gate dt) without artificial pumps.

## Prediction

Operating DWR's August 2018 SMSCG schedule reduced 15-min EC RMSE by 29.4% to 59.9% across all four Suisun Marsh stations while reproducing DWR's 68.3 m3/s net freshwater pumping, and seeding the 55-channel Columbia network at 2013 USGS GPS drifter launches cut 3-hour along-channel drift error by 86.2% vs velocity persistence with 11.7 min bar-crossing accuracy.

## Decision

Retain the machine-checked 4-region completeness ledger, apply_bed_max DEM bridge-deck filtering, the C93 seaward TVD sign fix, the permanent C94A pytest tracer plumbing audit, and the separated Suisun Marsh SMSCG / North-vs-South Bay topology in Release v1.6.0.

## Limitations

At 1-hour lead inside the Columbia River North/South Jetty tips, 1D section-mean currents cannot resolve 2D lateral jetty-tip eddies, so initial-velocity GPS persistence has lower 1-hour MAE (382.4 vs 1,601.0 m) before tidal phase reversal gives the 1D network its +86.2% 3-hour advantage.

Post-operation salinity rebound at eastern Montezuma Slough (MSL) is slower in the 1D marsh reach than observed (17.0 vs 0.48 days half-rebound) because western Nurse/Denverton Slough lateral tidal-creek dispersion is aggregated into a single 32 km2 gated marsh prism.

## Reproduction

Run python tools/validation/v160_completeness_and_severe_weather_20261210/check_completeness.py and pytest python/tests/test_hydrographic_completeness.py python/tests/test_tracer_plumbing_audit.py, and inspect the C93, C94A, C94B, and C94C JSON receipts under tools/validation/v160_completeness_and_severe_weather_20261210/evidence/.

## Record history

- 2026-12-10 · Completed 4-region hydrographic completeness audit, C93 seaward TVD sign repair, C94A passive tracer plumbing suite, C94B Aug 2018 Suisun SMSCG replay, and C94C 2013 USGS Columbia GPS drifter validation.

[Evidence and original files](https://tripofisch.com/sturgeon/lab-notebook/geographic-completeness-tracer-plumbing-smscg-and-columbia-drifters-c93-c94-20261210.html#evidence) · [Record](https://tripofisch.com/sturgeon/lab-notebook/records/geographic-completeness-tracer-plumbing-smscg-and-columbia-drifters-c93-c94-20261210.json)
