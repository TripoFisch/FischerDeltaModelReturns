# Carquinez 2x3 Drag-vs-Boundary Factorial, Absorbed Delta Saint-Venant Momentum, CUDEM Dam-Tailwater Thermal Crossing, Storm Washload, and Rotterdam Top-Interface Wind Mixing (C83-C87)

[Sturgeon lab notebook](https://tripofisch.com/sturgeon/lab-notebook/carquinez-2x3-factorial-cudem-dam-thermal-and-rotterdam-wind-c83-c87-20261209.html) · Coupling and restart · 2026-12-09 · completed

Executed five multi-climate post-v1.4.0 physics and attribution campaigns (C83-C87) across California, the Columbia River, Rotterdam, and Istanbul's Bosphorus. (1) C84 filled the missing cell in the 2x3 Carquinez factorial (signed_gg in {False, True} x form_drag in {OFF, <=1600 m, <=2000 m}) across 5 climates on dual-depth Benicia (71 ft & 19 ft) and Face-19 late-flood bottom-salt import: signed per-layer Golden Gate boundary flux WITH ZERO Carquinez form drag (signed_gg=True, drag=OFF) beat v1.4.0 throat-gated form drag in 4/5 climates and across the 5-climate average (Dual-Depth Benicia 9,034.4 vs 10,362.5 uS/cm; 5-station EC 2,992.4 vs 3,108.1 uS/cm), cutting Feb 2024 flood 5-station RMSE from 2,173.0 to 1,474.6 uS/cm (-30.8% better than 1D 2,131.5 uS/cm) and Nov 2026 5-station RMSE from 2,755.8 to 2,262.1 uS/cm while eliminating the 1,600/2,000 m width-cutoff parameter. (2) C83 expanded Suisun/Delta hydraulics to an absorbed SaintVenant network (Grizzly/Honker/Marsh hypsometric pools + 92-96 km Sac/SJR tidal absorption + dynamic Threemile Slough), cutting Port Chicago centered stage RMSE to 0.149-0.208 m across 5 climates and lifting Rio Vista tidal-discharge r from 0.679 to 0.883-0.904, while isolating ~740 m2/s Backward-Euler upwind numerical diffusion when driving scalar advection directly (addressed in C88). (3) C85A & C85B routed measured Bonneville Dodson (453630122021400) + Willamette (14211720) tailwater heat on true CUDEM hydraulic depth (11.4 m) with cloud cover and tidal excursion, solving the Aug 2023 warm bias (1.118 -> 0.236 C RMSE, -78.9%) and hitting 0.251 C and 0.212 C across untouched Jun-Jul and Sep 2023 20 C salmonid threshold-crossing episodes (252/271 hrs >=20 C), while live Freeport (11447650) storm sediment cut Feb 2024 Mallard upper turbidity RMSE by 54.1% (30.79 -> 14.12 NTU, 2.8e-15 4-pool closure). (4) C86 added top-interface-only (0-1) wind-stirred entrainment (m_wind = 0.55, ref:wu1982wind) to Rotterdam's 3-layer block, cutting Nov 23 5-station median chloride RMSE by 32.8% (613.0 -> 412.0 mg/L; windy days 445.5 -> 265.5 mg/L, -40.4%), Sep 05 low-flow by 24.7% (1,549.5 -> 1,166.5 mg/L), and Nov 13 storm by 19.0% (1,337.0 -> 1,082.5 mg/L). (5) C87 verified Bosphorus steric drop (0.04-0.07 m -> 10,691-16,503 m3/s upper and 5,584-6,988 m3/s lower vs Jarosz et al. 2011) and mooring-depth wave buoy selection (46050 137 m beating shallow 46211 38 m by -28.0%, 0.828 -> 0.596 m, in the Jan 2024 Columbia mega-storm).

## Question

Does the v1.4.0 Carquinez flushing improvement come from throat-gated form drag or from the per-layer signed Golden Gate ocean boundary; can absorbed Delta Saint-Venant momentum, CUDEM hydraulic-depth tailwater thermal routing, live upstream storm sediment gauges, and top-interface wind entrainment close the remaining v1.4.0 accuracy gaps across climates without adding ad-hoc regional parameters?

## Method

Ran a full 6-arm (2 x 3) Carquinez factorial (signed_gg in {False, True} x drag_max_w in {None, 1600 m, 2000 m}) across 5 California 14-day climates (Nov 2026, untouched Oct 2023, Sep 2022 drought, Feb 2024 flood, Jun 2023 snowmelt), scoring both USGS 11455780 Benicia elevations (71 ft & 19 ft), Face-19 Days 10-14 bottom salt import, and 4 inland CDEC stations.

Constructed an absorbed SaintVenant Western/Central Delta network for C83; routed measured USGS Dodson + Willamette temperatures across 4 Columbia windows including untouched Jun-Jul 2023 warming and Sep 2023 cooling 20 C crossings (C85A); drove dual-depth Mallard storm turbidity from live USGS 11447650 Freeport + 11303500 Vernalis 63680 sensors (C85B); tested Block::set_top_wind_entrainment(m_wind in {0.0, 0.55, 1.15}) across 5 Rotterdam climates (C86); and audited Bosphorus steric drops, Redwood City mudflat heat, and NDBC 46050 vs 46211 wave mooring depths (C87).

## Measured

Dual-depth USGS 11455780 Benicia EC (71 ft & 19 ft), CDEC 15-min EC (MAL, ANH, JER, EMM), NOAA 9415144 Port Chicago stage, USGS 11455420 Rio Vista & 11337190 Jersey tidal discharge, USGS 453630122021400 Dodson & NOAA 9440422 Longview water temperature, USGS 11447650/11303500/11185185 turbidity, 5-station multi-depth Rijkswaterstaat Rotterdam chloride + KNMI wind, Jarosz et al. (2011) Bosphorus ADCP section fluxes, NOAA 9414523 Redwood City temperature, and NDBC 46050/46211/46243 wave buoys.

## Results

C84 Carquinez 2x3 Factorial: (signed_gg=True, drag=OFF) scored 9,034.4 uS/cm 5-climate mean Dual-Depth Benicia RMSE and 2,992.4 uS/cm 5-station RMSE (vs 10,362.5 and 3,108.1 for drag<=1600 m; 12,296.5 and 3,370.9 for unsigned_gg, drag=OFF). In Feb 2024 flood, 5-station RMSE dropped from 2,173.0 to 1,474.6 uS/cm (beating 1D 2,131.5 by -30.8%), and Nov 2026 dropped from 2,755.8 to 2,262.1 uS/cm (Dual-Depth Benicia 10,024.6 -> 6,631.8 uS/cm). Throat form drag helped only in Jun 2023 snowmelt upper-sensor stratification (addressed via wind mixing in C90).

C83 Absorbed Delta Momentum: Port Chicago centered stage RMSE fell to 0.149-0.208 m across all 5 climates (vs 0.373-0.375 m unabsorbed 3L), and Rio Vista tidal-discharge correlation rose from 0.679 to 0.883 in Nov 2026 and 0.898-0.904 in holdouts. Backward-Euler 1st-order upwind scalar advection on oscillating sv_flows added ~740 m2/s numerical diffusion, motivating C88 TVD flux limiting.

C85A & C85B Thermal & Storm Sediment: True CUDEM hydraulic depth (11.4 m) + cloud cover + tidal excursion cut Aug 2023 Longview temperature RMSE from 1.118 C (+1.108 C bias) to 0.236 C (+0.152 C bias, -78.9%), and scored 0.254 C (Nov 2026), 0.251 C (Jun-Jul 2023 20 C up-crossing: 252 modeled vs 271 observed hours >=20 C), and 0.212 C (Sep 2023 20 C down-crossing: 43 vs 39 hours >=20 C). Live Freeport storm turbidity cut Feb 2024 Mallard upper RMSE from 30.79 to 14.12 NTU (-54.1%, 4-pool closure <=2.8e-15).

C86 Rotterdam Wind & C87 Audits: m_wind = 0.55 cut 5-station median chloride RMSE on Nov 23 (613.0 -> 412.0 mg/L, windy 445.5 -> 265.5 mg/L), Sep 05 low-flow (1,549.5 -> 1,166.5 mg/L), and Nov 13 storm (1,337.0 -> 1,082.5 mg/L), tied Mar 07 freshet (540 vs 531 mg/L), and trailed m_wind = 0.0 only on Oct 2022 drought (1,152 vs 976 mg/L). Bosphorus steric drop 0.04-0.07 m yielded 10,691-16,503 m3/s upper and 5,584-6,988 m3/s lower layer transport (matching Jarosz et al. 2011), and deep mooring 46050 (137 m) beat pre-broken 46211 (38 m) by -28.0% (0.596 vs 0.828 m) at Clatsop Spit in Jan 2024.

## Physics

Complete 2x3 boundary-vs-form-drag attribution on the above-sill-repaired 3-layer solver; full tidal-absorption SaintVenant network (Grizzly/Honker/Suisun Marsh pools + 92-96 km Sac/SJR tidal reaches + dynamic Threemile Slough); CUDEM hydraulic-depth (A/B = 11.4 m) thermal inertia with cloud-attenuated shortwave and tidal reversal; measured Freeport/Vernalis suspended-sediment boundary loading with 4-pool mass closure; Kato-Phillips / Wu (1982) top-interface-only wind-shear entrainment (u_*w^3 / [g (drho/rho) h_0]) preserving deep pycnocline memory; steric Black-to-Marmara sea-level drop; and shoaling-free deep-water wave-mooring cascade.

## Prediction

Removing Carquinez form drag under the signed Golden Gate boundary improves 5-climate Dual-Depth Benicia RMSE by 12.8% (10,362.5 -> 9,034.4 uS/cm) and Feb 2024 flood 5-station RMSE by 32.1% (2,173.0 -> 1,474.6 uS/cm). CUDEM hydraulic-depth Dodson thermal routing drops Columbia Longview temperature RMSE to 0.212-0.254 C across all four seasonal and 20 C-crossing windows. Live Freeport sediment cuts Feb 2024 atmospheric-river turbidity RMSE by 54.1% (30.79 -> 14.12 NTU). Top-interface wind entrainment (m_wind = 0.55) cuts Rotterdam chloride RMSE in 3/5 climates by 19-33% (412.0 mg/L on Nov 23, 265.5 mg/L on windy days) and ties spring freshet, while First-order Backward-Euler upwind advection on oscillating SaintVenant flows requires TVD flux limiting (tested in C88).

## Decision

Retain signed per-layer ocean boundary with Carquinez form drag OFF as the cleaner zero-cutoff default; retain Block::set_top_wind_entrainment in layered.rs; wire Dodson (453630122021400) tailwater temperature and explicit mooring-depth offshore wave cascade into regional configs; and advance directly to Wave-2 C88-C91 (Minmod TVD flux limiting for sv_flows, Lekhaven p95 drought stratification audit, cross-estuary wind portability, and salinity-flocculated storm settling).

## Limitations

First-order Backward-Euler upwind advection smears oscillating SaintVenant tidal excursion unless paired with a 2nd-order TVD flux limiter and sub-stepping (tested immediately in C88).

Freeport (11447650) sits upstream of the Yolo Bypass weirs, so moderate storms that spill part of Sacramento washload into Yolo/Cache Slough over-deliver turbidity to Mallard when routed 1:1 without bypass split accounting (18.18 NTU in Jan 2024 vs 14.12 NTU in Feb 2024).

## Reproduction

Inspect tools/validation/v150_grand_multiclimate_and_network_overhaul_20261209/evidence/c83_to_c87_summary.json and run cargo test --release -p fdmr-math top_wind_entrainment.

## Record history

- 2026-12-09 · Completed C83-C87 Wave-1 multi-climate attribution and physics experiments on 32-vCPU compute.

[Evidence and original files](https://tripofisch.com/sturgeon/lab-notebook/carquinez-2x3-factorial-cudem-dam-thermal-and-rotterdam-wind-c83-c87-20261209.html#evidence) · [Record](https://tripofisch.com/sturgeon/lab-notebook/records/carquinez-2x3-factorial-cudem-dam-thermal-and-rotterdam-wind-c83-c87-20261209.json)
