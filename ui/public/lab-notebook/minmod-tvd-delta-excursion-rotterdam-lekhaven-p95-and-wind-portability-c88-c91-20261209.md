# Minmod TVD Coupled Delta Tidal Excursion, Lekhaven p95 Drought Stratification Diagnostic, Cross-Estuary Wind Portability, and Salinity-Flocculated Mud Settling (C88-C91)

[Sturgeon lab notebook](https://tripofisch.com/sturgeon/lab-notebook/minmod-tvd-delta-excursion-rotterdam-lekhaven-p95-and-wind-portability-c88-c91-20261209.html) · Delta: transport implementation and observation operators · 2026-12-09 · completed

Executed four Wave-2 follow-up experiments (C88-C91) testing the specific numerical and physical hypotheses raised by C83-C86 across 5-climate California and Rotterdam suites. (1) C88 added 2nd-order conservative Minmod TVD antidiffusive flux limiting (ref:sweby1984) plus 3x sub-stepping (dt = 300 s) to TransientBranchedSalinity1D driven by absorbed SaintVenant tidal flows on top of form-drag-free signed Golden Gate (signed_gg=True, drag=OFF): removing Backward-Euler upwind numerical smearing cut 5-climate mean 4-station inland EC RMSE by 18.4% vs v1.4.0 (1,587.5 -> 1,295.5 uS/cm; 5-station 3,108.1 -> 2,833.6 uS/cm; Dual-Depth Benicia 9,034.4 uS/cm), dropped Feb 2024 flood 5-station RMSE to 1,377.4-1,401.6 uS/cm (-34.2% better than 1D 2,131.5 uS/cm), dropped untouched Oct 2023 from 5,048.2 to 3,585.1 uS/cm, and bounded Mallard M2 tidal phase error tightly between -48.0 and -56.0 deg across all 5 climates (eliminating 128-179 deg low-flow phase flips). (2) C89 tested Ri_w-braked vs unbraked top-interface wind entrainment in Rotterdam with full paired-depth Lekhaven (-2.5 m vs -7.0 m) p95 stratification scoring: unbraked m_wind = 0.55 won the 5-climate suite (870.6 vs 1,001.3 mg/L at m_wind = 0.0 and 888.6 mg/L Ri_w-braked), and the Lekhaven diagnostic falsified the 'drought over-mixing' hypothesis by showing Oct 2022 -2.5 m water remained -1,000 mg/L too fresh while -7.0 m was +319 mg/L too salty (p95 contrast 3,241 vs 843 mg/L measured, worsening to 3,587 mg/L when braked). (3) C90 ported Rotterdam's top-interface wind kernel directly to San Pablo / Carquinez (m_wind = 0.35, live Golden Gate NOAA 9414290 wind, drag=OFF), achieving a 2,803.7 uS/cm 5-climate 5-station average and rescuing Jun 2023 snowmelt 5-station RMSE by -37.4% (3,647.6 -> 2,281.6 uS/cm). (4) C91 verified salinity-flocculated mud settling w_s(S) leaves blown-fresh Feb 2024 untouched (<0.03%) while trimming brackish Jan 2024 RMSE (-2.4%, 18.183 -> 17.742 NTU, 4.96e-15 mass closure).

## Question

Does 2nd-order conservative Minmod TVD flux limiting eliminate the 1st-order upwind diffusion penalty when driving TransientBranchedSalinity1D from oscillating SaintVenant flows; was Rotterdam's Oct 2022 drought wind result caused by over-mixing or residual under-mixing; and does top-interface wind entrainment transfer portably to San Pablo / Carquinez snowmelt stratification without Carquinez form drag?

## Method

Ran 3 C88 Minmod TVD + 3x sub-stepped arms ((k_scale, sv_gain) in {(0.30, 0.45), (0.50, 0.35), (0.70, 0.25)}) and 2 C90 San Pablo / Carquinez wind-entrainment arms (bay_m_wind in {0.35, 0.65}) across all 5 California 14-day climates with signed_gg=True and drag_max_w=None.

Ran 15 C89 Rotterdam 3-layer simulations (m_wind in {0.35, 0.55} unbraked vs m_wind = 0.58 Ri_w-braked across all 5 Dutch climates) extracting full lekhaven_stratification_summary (p95_measured, p95_model, rmse) and paired -2.5 m / -7.0 m depth biases, plus 6 C91 salinity-flocculated storm turbidity runs across Jan 2024 and Feb 2024.

## Measured

5-climate California dual-depth USGS 11455780 Benicia + 4-station 15-min CDEC (MAL, ANH, JER, EMM) EC and M2 harmonic amplitude/phase; 5-climate Rijkswaterstaat 5-station chloride and paired Lekhaven (-2.5 m, -7.0 m) stratification; and dual-depth USGS 11185185 Mallard storm turbidity.

## Results

C88 Minmod TVD + Absorbed SaintVenant Flows: c88_tvd_minmod_k0p50_g0p35 achieved 1,295.5 uS/cm 5-climate mean 4-station inland RMSE (vs 1,587.5 in v1.4.0 and 1,925.0-2,256.6 in C83 1st-order upwind) and 2,833.6 uS/cm 5-station RMSE (Nov 2026: 2,249.2 uS/cm; Oct 2023: 3,585.1; Sep 2022 drought: 3,387.4; Feb 2024 flood: 1,401.6 vs 1D 2,131.5; Jun 2023 snowmelt: 3,544.7), while holding Mallard M2 phase error between -48.0 and -56.0 deg across all 5 climates.

C89 Rotterdam Wind Braking Falsification: Across Nov 23, Oct 2022, Sep 05, Nov 13, and Mar 07, unbraked m_wind = 0.55 averaged 870.6 mg/L median RMSE (412.0, 1152.0, 1166.5, 1082.5, 540.0 mg/L), beating m_wind = 0.0 (1,001.3 mg/L), Ri_w-braked 0.58 (888.6 mg/L), and m_wind = 0.35 (923.0 mg/L). In Oct 2022 drought, Lekhaven -2.5 m bias was -1,000 mg/L and -7.0 m bias was +319 mg/L (p95 contrast 3,241 vs 843 mg/L obs; Ri_w braking worsened p95 to 3,587 mg/L), proving the wedge remained under-mixed at the surface rather than over-mixed.

C90 Cross-Estuary Wind Portability & C91 Flocculation: Adding Golden-Gate-driven m_wind = 0.35 to San Pablo / Carquinez (drag=OFF) yielded 2,803.7 uS/cm 5-climate 5-station RMSE, cutting Jun 2023 snowmelt 5-station RMSE from 3,647.6 to 2,281.6 uS/cm (-37.4%) and Oct 2023 from 4,548.6 to 3,737.2 uS/cm (-17.8%). In C91, alpha_floc = 9.0 changed blown-fresh Feb 2024 turbidity by <0.03% (21.324 -> 21.317 NTU) while reducing brackish Jan 2024 upper RMSE from 18.183 to 17.742 NTU (4.96e-15 mass closure).

## Physics

Conservative Sweby (1984) Minmod TVD deferred-correction antidiffusive flux limiting (0.5 * |Q| * (1 - |Q| dt / V_up) * minmod(dC_up, dC_face)) on implicit Backward-Euler branched 1D tidal advection; paired-depth (-2.5 m vs -7.0 m) p95 vertical chloride contrast diagnostics under top-interface Kato-Phillips wind entrainment; cross-estuary wind-shear pycnocline erosion in wide shallow bays (San Pablo Bay during summer snowmelt seabreezes); and Krone brackish clay flocculation settling enhancement above 0.35 psu.

## Prediction

Minmod TVD + 3x sub-stepping (k_scale = 0.50, sv_gain = 0.35) lowers 5-climate 4-station inland Delta EC RMSE to 1,295.5 uS/cm (lowest recorded across all 91 campaigns) while keeping Mallard M2 phase bounded (-48 to -56 deg) across all 5 climates. Unbraked m_wind = 0.55 reduces 5-climate Rotterdam median chloride RMSE by 13.1% (1,001.3 -> 870.6 mg/L) and lowers Nov 23 Lekhaven stratification RMSE from 1,073 to 911 mg/L (p95 2,458 -> 2,078 mg/L). Porting m_wind = 0.35 to San Pablo / Carquinez cuts Jun 2023 snowmelt 5-station RMSE from 3,647.6 to 2,281.6 uS/cm without form drag.

## Decision

Promote tvd_minmod=True capability in TransientBranchedSalinity1D (shoal.py) and unbraked m_wind = 0.55 top-interface wind entrainment for Rotterdam 3-layer runs; document the falsified Oct 2022 drought over-mixing hypothesis and Yolo Bypass first-flush sediment split cleanly in the v1.5.0 release ledger.

## Limitations

In extreme multi-month Rotterdam droughts (Oct 2022), upstream river ports pinned to 107 mg/L continue to supply fresh surface water faster than local wind shear mixes salt upward (-1,000 mg/L bias at -2.5 m), pointing to longitudinal salt dispersion upstream into the Lek/Oude Maas network seam.

San Pablo / Carquinez wind entrainment (m_wind = 0.35) strongly improves summer snowmelt when fresh lenses meet strong afternoon seabreezes, whereas winter storm flushing (Feb 2024) prefers m_wind = 0.0 (1,401.6 vs 2,124.2 uS/cm), motivating season/fetch-resolved wind projection rather than a single bay-wide scalar.

## Reproduction

Inspect tools/validation/v150_grand_multiclimate_and_network_overhaul_20261209/evidence/c88_to_c91_summary.json and run pytest python/tests/.

## Record history

- 2026-12-09 · Completed C88-C91 Wave-2 hypothesis-discriminating suite on 32-vCPU compute.

[Evidence and original files](https://tripofisch.com/sturgeon/lab-notebook/minmod-tvd-delta-excursion-rotterdam-lekhaven-p95-and-wind-portability-c88-c91-20261209.html#evidence) · [Record](https://tripofisch.com/sturgeon/lab-notebook/records/minmod-tvd-delta-excursion-rotterdam-lekhaven-p95-and-wind-portability-c88-c91-20261209.json)
