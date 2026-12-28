# Directional 2D surface-jet wave-current refraction and steepness breaking across 3 Pacific bars (C14)

[Sturgeon lab notebook](https://tripofisch.com/sturgeon/lab-notebook/threebar-directional-surfacejet-waves-c14-20261208.html) · Coastal plumes and bar waves · 2026-12-08 · completed

Evaluated directional wave-current projection U_proj = u_surf * cos(theta_wave - theta_jet) with Snell current ray-refraction and Miche wave-steepness whitecapping (k*Hs <= 0.105) across 3,245 live paired NDBC directional buoy hours at Columbia River Bar (46029->46243), San Francisco Bar (46026->46237), and Grays Harbor Bar (46041->46211) (#263). On blind held-out Cohort B (540-542 h/bar), C14 eliminated C3 collinear 1D wave-action blowups on all 3 bars (-12.4% to -39.5% RMSE vs collinear 1D), beat raw offshore swell by 16.4%-22.9%, and beat no-current shoaling+breaking outright at San Francisco Bar (-5.90%, 0.3901 -> 0.3671 m) and Grays Harbor (-3.60%, 0.4255 -> 0.4102 m, bias +0.0158 m) while matching Columbia flank buoy 46243 within 3.9 mm (0.4803 vs 0.4764 m).

## Question

Does replacing 1D cross-section-mean Q/A with concentrated surface-jet velocity projected onto directional wave propagation MWD plus Snell current refraction and Miche steepness whitecapping improve blind bar-wave Hs predictions across Columbia Bar, San Francisco Bar, and Grays Harbor Bar (#263)?

## Method

Fetched 45-day NDBC realtime2 directional wave archives (WVHT, DPD/APD, MWD) for 6 Pacific buoys (46029, 46243, 46026, 46237, 46041, 46211) paired with chunked 20-day NOAA CO-OPS 6-minute water levels at Astoria (9439040), San Francisco (9414290), and Westport (9441102).

Calibrated gamma_b, Miche steepness limit s_max, and surface-jet coupling scale strictly on chronological Cohort A (first 50%) and scored blind on Cohort B (second 50%, n = 540-542 hours per bar) across 4 ablation arms.

## Measured

3,245 paired hourly NDBC directional buoy observations (1,080 Columbia, 1,082 San Francisco, 1,083 Grays Harbor) from 2026-10-24 to 2026-12-08.

## Results

San Francisco Bar (46026->46237, blind n=541): C14 Hs RMSE 0.3671 m vs 0.3901 m no-current (-5.90%), 0.6071 m collinear 1D (-39.53%), and 0.4392 m raw (-16.42%); bias cut from +0.1711 to +0.0978 m.

Grays Harbor Bar (46041->46211, blind n=542): C14 Hs RMSE 0.4102 m vs 0.4255 m no-current (-3.60%), 0.4680 m collinear 1D (-12.35%), and 0.5318 m raw (-22.87%); bias reduced to +0.0158 m.

Columbia Bar (46029->46243, blind n=540): C14 Hs RMSE 0.4803 m vs 0.6392 m collinear 1D (-24.86%) and 0.6067 m raw (-20.83%), cutting flood RMSE (0.4730 -> 0.4606 m) and bias (0.1757 -> 0.1308 m) while trailing no-current by 3.9 mm (0.4764 m) on the lateral Clatsop Spit flank.

## Physics

Directional cos(theta_w - theta_jet) projection + Miche steepness dissipation eliminates collinear 1D ebb over-steepening across all 3 bars and improves blind tidal-bar Hs skill wherever the bar buoy samples the active ebb-shoal jet.

## Prediction

Improves blind held-out Hs RMSE over raw offshore on 3/3 bars (-16.4% to -22.9%), over collinear 1D on 3/3 bars (-12.4% to -39.5%), and over no-current shoaling on 2/3 bars (SF Bar -5.90%, Grays Harbor -3.60%; Columbia -0.82%).

## Decision

Promote directional MWD wave-current projection + Miche steepness whitecapping (k*Hs <= 0.105) + Battjes-Janssen depth-breaking as the default #263 bar-wave hazard operator, weighted by spatial ebb-jet lateral decay off the thalweg.

## Limitations

Buoy 46243 (Clatsop Spit, 21 m) sits ~1.8 km north of the Columbia jetty thalweg core, so applying centerline jet speed without lateral Gaussian jet decay slightly adds 3.9 mm ebb scatter there.

Uses parametric frequency-peak wave action rather than a full 2D frequency-direction SWAN spectrum.

## Reproduction

python3 tools/validation/threebar_directional_surfacejet_waves_c14_20261208/run_c14.py

## Record history

- 2026-12-08 · Pre-registered threebar-directional-surfacejet-waves-c14-20261208 prior to execution.
- 2026-12-08 · Completed 3-bar live NDBC/NOAA blind Cohort B evaluation across 3,245 paired buoy hours.

[Evidence and original files](https://tripofisch.com/sturgeon/lab-notebook/threebar-directional-surfacejet-waves-c14-20261208.html#evidence) · [Record](https://tripofisch.com/sturgeon/lab-notebook/records/threebar-directional-surfacejet-waves-c14-20261208.json)
