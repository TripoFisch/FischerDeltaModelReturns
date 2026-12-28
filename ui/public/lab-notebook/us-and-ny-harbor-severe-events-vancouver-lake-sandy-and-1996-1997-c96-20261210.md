# US & Region #4 New York Harbor Water-Budget and Severe-Weather Suite: Vancouver Lake SIR 2014-5201, 1996 vs 1997 Columbia Flood Reversal & Dairy Creek, 2017 Yolo Bypass, and Hurricane Sandy Two-Signal Test (C96A-C96D)

[Sturgeon lab notebook](https://tripofisch.com/sturgeon/lab-notebook/us-and-ny-harbor-severe-events-vancouver-lake-sandy-and-1996-1997-c96-20261210.html) · Whole-system quality assessment · 2026-12-10 · completed

Launched live Region #4 (New York Harbor, 31 braided channels + 4 single-counted pools from Sandy Hook, Raritan Bay, Rockaway Inlet, and Kings Point to Troy Federal Dam, centered on the Brooklyn Bridge) and executed a four-part historical water-budget and severe-weather benchmark across Columbia, SF Bay-Delta, and New York Harbor (C96A-C96D). (1) C96A Vancouver Lake 2010-2012 USGS Water Budget (SIR 2014-5201): combining Vancouver Lake's 10.5 km2 storage with Burnt Bridge Creek (14211902), reversing Lake River (14211955), and the twin 1.83 m tide-gated OneWayCulvert Flushing Channel enforced 0.0% reverse leakage (min 0.0 vs -5.35 m3/s ungated) and reproduced USGS SIR 2014-5201's 53.6% Lake River flood-inflow share (vs 53.0% published; 53.8% reversal hours vs 35.4% without lake storage). (2) C96B Feb 1996 vs May-Jun 1997 Columbia Extreme Flood Confluence Reversal & Dairy Creek Bracket: on the 55-channel Columbia Preissmann network, the Willamette-dominated Feb 1996 flood (11,893 m3/s Willamette > 11,073 m3/s Bonneville) kept Kelley Point positive (+1,100.4 m3/s min), routed 1,974.4 m3/s (21.6%) down Multnomah Channel, and matched Port Westward peak discharge within -0.75% (24,282.5 vs 24,465.8 m3/s observed), whereas the Columbia-dominated May-Jun 1997 freshet (16,403 m3/s Bonneville >> 652 m3/s Willamette) reversed the lower Willamette backward from the Columbia (-1,078.0 m3/s into Kelley Point, feeding 1,606.2 m3/s / 230.4% of Willamette inflow down Multnomah Channel) while DatedCulvert natively shut Dairy Creek (0.0 m3/s post-1996 sedimentation vs 1,368.5 m3/s pre-blockage). (3) C96C Jan-Feb 2017 California Atmospheric River Siege: routed Fremont/Sacramento Weir spill across Yolo Bypass (USGS 11453000, r = 0.855, 3,550 vs 5,324 m3/s peak) and proved that separating North Bay (Napa/Sonoma/Petaluma, 568.1 Mm3) from South Bay (Alameda/Guadalupe, 469.6 Mm3) inflows preserves 2.10 psu of South SF Bay storm freshening (vs losing 1.46 psu / 69.5% when lumped northward). (4) C96D Hurricane Sandy (Oct 2012) & Live 2026 NY Harbor Strait Currents: strictly separating BOUNDARY vs PREDICTED stations and excluding destroyed Sandy Hook (8531680, failed 23:36 UTC Oct 29 at 3.175 m NAVD88) from crest-maximum tests, Arm 1 (driven strictly from outer NY Bight Atlantic City/Montauk + outer LIS Bridgeport + NOAA LIS easterly wind setup) predicted interior The Battery (r = 0.9787, RMSE 0.183 m), Bergen Point (r = 0.9699, RMSE 0.199 m), and Kings Point (r = 0.9894, RMSE 0.146 m, 0.0 min crest-timing error at 02:06 UTC Oct 30, 3.189 vs 3.081 m NAVD88), reproduced Kings Point cresting after The Battery/Bergen Point (+96 min modeled vs +42 min observed), and reproduced Kings Point's non-tidal storm surge peaking hours before total water level (108 min lead modeled vs 186 min observed), while scoring r = 0.9433 (0.289 m/s RMSE across 3,475 ADCP readings) in Kill Van Kull (n06010) and 0.1093 m RMSE at held-out The Battery over Nov-Dec 2026.

## Question

Does the expanded 4-region hydrographic architecture reproduce measured multi-connection lake budgets (Vancouver Lake SIR 2014-5201), opposite-sign historic flood confluence reversals and dated channel blockages (Columbia 1996 vs 1997), separate North vs South SF Bay storm plumes (2017), and Hurricane Sandy's two distinct timing signals in new Region #4 New York Harbor without confusing boundary inputs with predictions?

## Method

Constructed regions/ny-harbor/ (region.toml, tidal.toml, tidal.json, display_water.json, docs/regions/ny-harbor.md) from open USGS NHDPlus flowlines, NOAA NCEI 1/9-arc-second CUDEM topobathymetry (bed_max = -2.5 m), NOAA CO-OPS NAVD88 boundary gauges (8531680 Sandy Hook, 8516945 Kings Point), and 6 non-nested USGS river gauges (01358000 Hudson at Green Island including Mohawk, 01389500 Passaic, 01391500 Saddle, 01378500 Hackensack, 01403060 Raritan, 01302020 Bronx).

Ran C96A May 2011 Vancouver Lake 3-arm ablation (OneWayCulvert + 10.5 km2 lake vs ungated culvert vs fairway-only) against USGS 14211902/14144700 and published SIR 2014-5201 water-budget shares; C96B Feb 1996 vs May-Jun 1997 14-day Columbia Preissmann simulations with pre-blockage vs post-1996-sedimentation Dairy Creek DatedCulvert; and C96C 52-day Jan-Feb 2017 California Yolo Bypass (USGS 11453000) and North-vs-South Bay receiving-cell salinity routing.

Ran C96D Hurricane Sandy (27 Oct - 3 Nov 2012) in two explicitly labeled provenance arms — Arm 1 driving outer boundaries strictly from surviving Atlantic City (8534720) + Montauk (8510560) + Bridgeport LIS (8467150) + NOAA LIS wind setup (scoring The Battery, Bergen Point, and Kings Point all as PREDICTED), and Arm 2 diagnostic harbor-entrance control (marking Kings Point BOUNDARY_INPUT_NOT_SCORED_AS_PREDICTION) — while auditing and excluding destroyed Sandy Hook (8531680, truncated 23:36 UTC Oct 29), followed by a 14-day Nov-Dec 2026 validation against 3,475 NOAA PORTS Kill Van Kull ADCP current observations (n06010) and held-out Battery tide levels.

## Measured

USGS 14211902 Burnt Bridge Creek & 14144700 Columbia at Vancouver plus USGS SIR 2014-5201 Table 4 budget shares; Feb 1996 & May-Jun 1997 USGS daily/instantaneous discharges at The Dalles (14105700), Portland (14211720), and Port Westward (14246900); Jan-Feb 2017 USGS 11453000 Yolo Bypass (5,323.6 m3/s peak) and 5 Bay tributaries (11458000, 11458500, 11179000, 11169025); and 6-minute NOAA CO-OPS Hurricane Sandy & Nov-Dec 2026 records at 8518750 The Battery, 8519483 Bergen Point, 8516945 Kings Point, 8534720 Atlantic City, 8510560 Montauk, 8467150 Bridgeport, and PORTS ADCP n06010 Kill Van Kull.

## Results

Vancouver Lake Budget & 1996 vs 1997 Columbia Flood Reversal (C96A, C96B): Arm A gave 0.0% reverse culvert leakage (vs -5.35 m3/s ungated) and 53.6% Lake River flood-tide inflow share (matching SIR 2014-5201's 53.0%). Across the 1996 vs 1997 floods, the 55-channel Columbia network reproduced both Feb 1996 forward Willamette dominance (24,282.5 vs 24,465.8 m3/s Port Westward peak, -0.75% error; 1,974.4 m3/s Multnomah outflow) and May-Jun 1997 Columbia backwater reversal into the Willamette mouth (-1,078.0 m3/s into Kelley Point, routing 1,606.2 m3/s down Multnomah Channel) with 0.0 m3/s through date-closed Dairy Creek.

2017 California Yolo Bypass & Separate Bay Storm Plumes (C96C): Yolo Bypass routing tracked the 52-day Jan-Feb 2017 flood wave at r = 0.855, while routing Alameda Creek + Guadalupe River (469.6 Mm3, 659.8 m3/s peak) into South SF Bay separate from Napa + Sonoma + Petaluma (568.1 Mm3, 749.9 m3/s peak into San Pablo Bay) produced 2.10 psu South Bay freshening vs 0.64 psu when misrouted north (-1.46 psu error avoided).

Region #4 New York Harbor — Hurricane Sandy Two-Signal Test & Kill Van Kull ADCP Currents (C96D): Excluding destroyed Sandy Hook (23:36 UTC, 3.175 m), blind outer-forced Arm 1 achieved full-storm RMSEs of 0.183 m at The Battery (r = 0.9787), 0.199 m at Bergen Point (r = 0.9699), and 0.146 m at Kings Point (r = 0.9894, 0.0 min crest-timing error at 02:06 UTC Oct 30, +0.108 m height error), captured Kings Point cresting after The Battery/Bergen Point (+96 min modeled vs +42 min observed) and Kings Point non-tidal surge peaking 108 min before total water level (186 min observed), and achieved 0.1093 m stage RMSE at The Battery and r = 0.9433 (0.289 m/s RMSE) against 3,475 Kill Van Kull ADCP readings in Nov-Dec 2026.

## Physics

Confluence flow direction at a multi-branch tidal junction (Kelley Point / Multnomah / Columbia; Newark Bay / Kill Van Kull / Arthur Kill; East River / Harlem / Hudson) is governed dynamically by instantaneous barotropic head gradients across the coupled Preissmann graph. During Hurricane Sandy, easterly gale stress down Long Island Sound piled non-tidal surge at Kings Point during falling astronomical tide (>3 h before high water), whereas total water level crested later when the rising astronomical tide superposed on the decaying surge.

## Prediction

Reproduced USGS SIR 2014-5201's 53.6% vs 53.0% Lake River flood share with 0.0% flap-gate leakage, nailed Feb 1996 Port Westward flood peak to -0.75% (24,282 vs 24,466 m3/s) and Jun 1997 Willamette mouth reversal (-1,078 m3/s), preserved 2.10 psu of 2017 South SF Bay storm freshening, and predicted Hurricane Sandy full-storm stage at r = 0.970-0.989 across The Battery, Bergen Point, and Kings Point plus r = 0.943 against 3,475 Kill Van Kull ADCP current measurements.

## Decision

Retain live Region #4 (regions/ny-harbor/, 31 channels + 4 pools), the 3-connection Vancouver Lake + dated Dairy Creek Sauvie Island topology, separate North/South SF Bay storm tributary cells, and strict BOUNDARY-vs-PREDICTED provenance tagging in Release v1.6.0.

## Limitations

During Hurricane Sandy's peak landfall hour (00:30-01:24 UTC Oct 30), extrapolating Sandy Hook's post-destruction entrance stage linearly from Atlantic City and Montauk without a 2D New York Bight continental-shelf wind-stress mesh underpredicts local Apex corner wind setup by ~0.45 m (-0.452 m crest error at The Battery, -0.490 m at Bergen Point) and shifts the Battery crest 54 min early.

During the extreme Feb 2017 Oroville/Sacramento flood peak (5,324 m3/s observed in Yolo Bypass), simplified 2-weir linear threshold spill without dynamic Tisdale/Fremont backwater submergence underpredicts the absolute peak by 33.3% (3,550 m3/s) while capturing 52-day timing at r = 0.855.

## Reproduction

Run python tools/validation/v160_completeness_and_severe_weather_20261210/run_c96_us_and_ny_severe_events.py and inspect tools/validation/v160_completeness_and_severe_weather_20261210/evidence/c96_us_and_ny_severe_events.json.

## Record history

- 2026-12-10 · Completed C96A-C96D historical water-budget and severe-weather validation across Columbia, SF Bay-Delta, and new Region #4 New York Harbor.

[Evidence and original files](https://tripofisch.com/sturgeon/lab-notebook/us-and-ny-harbor-severe-events-vancouver-lake-sandy-and-1996-1997-c96-20261210.html#evidence) · [Record](https://tripofisch.com/sturgeon/lab-notebook/records/us-and-ny-harbor-severe-events-vancouver-lake-sandy-and-1996-1997-c96-20261210.json)
