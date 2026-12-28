# Multi-climate, multi-lunar-phase & BioSideCar campaign: Columbia dam tailwater thermal routing (#301), South SF Bay mudflats, Willamette floodplain scour, throat-gated strait drag (#299) & 4-climate Rotterdam Pareto (C76-C81)

[Sturgeon lab notebook](https://tripofisch.com/sturgeon/lab-notebook/multiclimate-lunar-dam-thermal-mudflat-floodplain-biosidecar-c76-c81-20261209.html) · Forecast verification · 2026-12-09 · completed

Executed six cross-geography, multi-climate, multi-lunar-phase, and BioSideCar ecological verification campaigns (C76-C81) leading up to Release v1.4.0. On the Lower Columbia (Issue #301), routing measured Bonneville Dam tailwater temperature at Dodson (USGS 453630122021400) plus Willamette confluence inflow (USGS 14211720) with compiled kPa surface heat flux to Longview (NOAA 9440422, 119 km downstream) cut Aug 2023 summer heatwave temperature RMSE by 64.1% against air-equilibrium forcing (3.118 -> 1.118 C; 0.691 C pure dam-advection dominance; 100% BioSideCar 20 C salmonid thermal-barrier agreement) and cut Nov 2026 early-winter RMSE by 81.8% (1.494 -> 0.272 C, bias -0.093 C). In South SF Bay (C77), the 4-segment converging quarter-wave funnel + 3-regime exposed/film/submerged mudflat thermal kernel cut Alameda stage RMSE by 60.3% during Jul 2023 perigean king tides (0.1795 -> 0.0713 m) and 54.5% in Nov 2026 (0.1692 -> 0.0770 m) with 0.455-0.578 C Redwood City water-temperature RMSE and 1.000 dry-mud thermal skin-jump agreement. On the Jan 2024 Willamette flood (Q_peak = 3,338 m3/s, C78), vegetated overbank floodplain storage cut Newberg stage RMSE by 39.2% (0.4514 -> 0.2745 m) while BioSideCar captured post-scour bivalve reset vs winter gravel-spawner cleaning (0.910 winter vs 0.255 unseasonable May flood). Restoring Rotterdam base mixing under [-4.5, closed] (C79) improved regional chloride RMSE across all 4/4 seasons (511.0 Nov 23, 860.0 Oct 22 drought, 1,377.5 Sep 26 low-flow, 1,273.5 Nov 13 storm), untouched Jan 2024 storm holdouts (C80) cut SF Bar wave RMSE by 36.0% (0.3495 -> 0.2236 m; 0.2238 spring vs 0.2234 neap) and Mallard turbidity RMSE by 48.3% (11.504 -> 5.949 NTU, 1.16e-15 mass residual) alongside 3-region BioSideCar bivalve depuration (8.23-10.93 d half-lives) and 280x anoxic marsh MeHg export jump, and throat-gated form drag set_form_drag_max_width (Issue #299, C81) cut 4-climate Bay-Delta 5-station salinity RMSE to 2,723-2,787 uS/cm (Nov), 3,065 uS/cm (Sep 22 drought), 2,145 uS/cm (Feb 24 flood), and 1,844-2,520 uS/cm (Jun 23 snowmelt).

## Question

Do the repaired v1.4.0 physical kernels — dam tailwater thermal routing (#301), throat-gated strait form drag (#299), 3-regime mudflat exposure, vegetated floodplain vs canyon bank geometry, U = 0 bar-wave shoaling, combined wave-current + ETM turbidity, and isolated BioSideCar filtration/scour/MeHg dynamics — generalize across opposite climates and lunar spring/neap cycles across all three live watersheds?

## Method

Evaluated 4 Rotterdam RWS+KNMI windows (Nov 23, Oct 2022 drought, Sep 2026 low-flow, Nov 13 storm) split by astronomical spring/neap lunar phase and wind speed across arm8, [-4.5, closed] low-mixing (C76), restored base mixing (ent=2.8e-5, exch=1.2e-5, ri=(8.0, 2.5), C79), and Pareto mid-mixing / [-4.0, -9.0] toe arms (C81A).

Tested Columbia Dodson (USGS 453630122021400) + Willamette (14211720) -> Longview (NOAA 9440422) thermal routing across Aug 2023 heatwave and Nov 2026 (C76B); South SF Bay converging funnel + 3-regime mudflats across Jul 2023 perigean king tides and Nov 2026 (C77); Jan 2024 Willamette flood stage and BioSideCar scour hysteresis (C78); untouched Jan 2024 SF Bar storm waves, Mallard storm turbidity, and 3-region BioSideCar biofilters.toml + MeHg fate (C80); and 4-climate SF Bay-Delta throat-gated form drag (1,600 m vs 2,000 m) on compiled wheel_biowaves_v6 (C81C).

## Measured

7,190 hourly NOAA/USGS Columbia thermal observations (Aug 2023 & Nov 2026); 28 days of South SF Bay NOAA water levels and temperatures (Jul 2023 & Nov 2026); Jan 2024 USGS Willamette flood hydrographs, NDBC 46026/46237 storm waves (342 h), and CDEC MAL 15-min storm turbidity (1,344 steps); 56 days of 5-station Rijkswaterstaat multi-depth chloride; and 56 days of 5-station Bay-Delta 15-min EC across 4 climates.

## Results

Columbia #301 dam tailwater thermal, South Bay mudflats & Willamette floodplain/scour (C76B, C77, C78): Dodson + Willamette thermal routing cut Longview RMSE from 3.118 to 1.118 C (-64.1%) in Aug 2023 (matching 100.0% of observed >20 C BioSideCar salmonid thermal-barrier hours, where air-equilibrium falsely predicted 23.6 C) and from 1.494 to 0.272 C (-81.8%) in Nov 2026. South SF Bay funnel + mudflats cut Alameda RMSE from 0.1795 to 0.0713 m (-60.3%, Jul 2023 king tide) and 0.1692 to 0.0770 m (-54.5%, Nov 2026) with 0.455-0.578 C Redwood City water-temp RMSE. Vegetated Willamette floodplain cut Jan 2024 Newberg flood RMSE by 39.2% (0.4514 -> 0.2745 m) while BioSideCar separated winter gravel-cleaning benefit (0.910) from unseasonable May flood penalty (0.255).

4-climate Rotterdam lunar audit & restored-mixing Pareto (C76A, C79, C81A): Restoring base entrainment/exchange under [-4.5, closed] on v5/v6 improved all 4 windows — Nov 23: 510.5-511.0 mg/L (windy 313.0-323.5, beating 1D SOBEK 556.5 / 365.0 mg/L), Oct 2022 drought: 860.0 mg/L (-26.8% vs baseline, Willmott 0.674, Lekhaven strat RMSE 669 vs 884), Sep 2026 low-flow: 1,377.5 mg/L (-24.3%, Willmott 0.661, -49.3% spring & -47.7% neap deep Lekhaven error reduction in C76A), and Nov 13 storm: 1,273.5 mg/L (Willmott 0.881).

Jan 2024 storm wave/turbidity holdouts, 3-region BioSideCar & 4-climate throat-gated Bay-Delta drag (C80, C81C): On the untouched Jan 2024 king-tide storm (peak H_s = 3.52 m), compiled U = 0 wave shoaling scored 0.2236 m RMSE (-36.0% vs 0.3495 m raw offshore, -40.9% vs 0.3781 m Doppler; 0.2238 m spring vs 0.2234 m neap), and combined wave-current + ETM turbidity cut Mallard RMSE by 48.3% (11.504 -> 5.949 NTU, 1.16e-15 mass closure). Native bio_step_benthic_filter verified 8.23-10.93 d contaminant depuration half-lives across sf-bay-delta, columbia, and rhine-meuse plus a 280x anoxic marsh MeHg export jump below 2 mg O2/L. Gating strait form drag via set_form_drag_max_width (1,600-2,000 m) cut Nov 2026 Benicia upper RMSE to 7,299-7,573 uS/cm (beating 1D 8,465.8 uS/cm) and 5-station RMSE to 2,722.9-2,786.9 uS/cm (-15% to -17% vs 1D 3,280.1 uS/cm) while preserving Sep 2022 drought (3,064.7 vs 4,121.8 uS/cm), Feb 2024 lower-sensor flushing (6,591.3 uS/cm), and Jun 2023 snowmelt (1,844.0-2,520.1 vs 5,059.5 uS/cm).

## Physics

Hypolimnetic dam-release thermal memory decoupled from local air temperature, throat-width-gated Borda-Carnot/bend headland form drag (width <= form_drag_max_width_m), quarter-wave converging embayment resonance and 3-regime intertidal mudflat submergence, compound overbank floodplain conveyance vs gorge wall climbing, and strictly seam-isolated BioSideCar bivalve clearance/depuration, gravel-scour hysteresis, and anoxic Hg -> MeHg methylation.

## Prediction

Measured Bonneville/Dodson tailwater boundary cuts Columbia thermal RMSE by 64.1% (Aug 2023 heatwave, 1.118 C) and 81.8% (Nov 2026, 0.272 C); South Bay funnel + mudflats cuts Alameda tide RMSE 54.5-60.3% (0.0713-0.0770 m); Willamette overbank floodplain cuts Newberg flood-stage RMSE 39.2% (0.2745 m); untouched Jan 2024 storm holdouts cut SF Bar wave RMSE 36.0% (0.2236 m) and Mallard turbidity RMSE 48.3% (5.949 NTU); Rotterdam 4-climate median chloride falls to 510.5-511.0 (Nov 23, beating 1D 556.5 mg/L), 860.0 (Oct 22 drought), 1,377.5 (Sep 26), and 1,273.5 mg/L (Nov 13 storm); and throat-gated form drag beats 1D Benicia + 5-station salinity across drought, snowmelt, and autumn.

## Decision

Promote Block::set_form_drag_max_width (#299) into crates/fdmr-math/src/layered.rs and crates/fdmr-py/src/lib.rs, freeze wheel_biowaves_v6 as the Release v1.4.0 physics kernel, and execute the grand 14-day all-shipping-regions bakeoff (C82) against v1.3.0, live agency 3D/1D models, and gauges.

## Limitations

During peak summer atmospheric heatwaves on the Lower Columbia, shallow lateral slough solar warming adds ~0.4 C diurnal variance around the dominant Bonneville/Willamette advected tailwater signal.

Upper-layer (-2.5 m) Lekhaven chloride in Rotterdam retains a -533 to -865 mg/L fresh bias across extreme drought due to 1D upstream river-node boundary freshness.

## Reproduction

Inspect tools/validation/v140_grand_14day_multiclimate_bakeoff_20261209/evidence/{c76_c78_summary,c79_c80_summary,c81_summary}.json.

## Record history

- 2026-12-09 · Completed C76-C81 multi-climate, multi-lunar, dam-thermal, mudflat, floodplain, and BioSideCar verification on wheel_biowaves_v6.

[Evidence and original files](https://tripofisch.com/sturgeon/lab-notebook/multiclimate-lunar-dam-thermal-mudflat-floodplain-biosidecar-c76-c81-20261209.html#evidence) · [Record](https://tripofisch.com/sturgeon/lab-notebook/records/multiclimate-lunar-dam-thermal-mudflat-floodplain-biosidecar-c76-c81-20261209.json)
