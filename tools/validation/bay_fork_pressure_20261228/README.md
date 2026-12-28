# Where do current and salt enter the Delta channels?

December 28, 2026 UTC. Seven registered experiments on the local repaired Sturgeon 2.1.2 baseline. The production model and published forecasts are unchanged. [Every station and comparison](matched.md) · [Previous channel study](../bay_channel_shapes_20261228/README.md) · [Input and result hashes](receipts.json)

## Holland Cut and Bacon Island

Bacon Island was too salty on average on all four starts. A rolling tide can still circulate salt even if the net flow is nearly zero. We checked the supply before changing any flow or salinity boundary.

| Start in 2026 | Matched readings | Mean error | Error from block means | Original RMSE | Hold | Separate junctions |
| --- | ---: | ---: | ---: | ---: | ---: | ---: |
| Sep 3 | 1,344 | +34.8 | 98.6% | 44.63 | 41.36 | 44.64 |
| Oct 3 | 1,343 | +190.7 | 99.7% | 192.55 | 100.80 | 192.57 |
| Nov 2 | 1,344 | +121.5 | 99.8% | 123.73 | 53.17 | 123.74 |
| Nov 19 | 306 | +168.6 | 99.5% | 171.21 | 19.72 | 171.22 |

Errors are conductivity in µS/cm. RMSE is the root mean square of model minus station measurements. Hold keeps the last reading. For each consecutive 25 hours we squared the mean of the matched errors, multiplied by the number of readings and divided the sum by the total squared error. The last block can be short. A high percentage can also arise from an initial inventory error, missing freshwater, mistaken mixing or biased residence time. It does not identify the source on its own.

![Separate troughs at Holland Cut and connected parts of the Mallard marshes](salt-paths.png)

1. [Two paths through the island](holland-pathways-plan.md). Of 198 transverse profiles, 106 had the dividing crest at or above +1 m, only 62 at +1.7 m. The outer ditch west of the levee is excluded. The two troughs share open water again before the model's junction 99. At +1.7 m the west side takes 47.2% of the divided storage and 48.8% of the discharge estimated from area, depth and length. Give each path its own salt, split throughflow by conveyance and changes in storage by volume. Mix only the shared ends, or also the overtopped sections. These are two limits on exchange at each fixed level. Every change in Bacon RMSE was under 0.003 µS/cm. Neutral subdivision agreed within 1.2e-11. At slack the paths can briefly carry opposite flows. We checked the signed sum at every step after a preliminary gross-flow comparison revealed that difference.
2. [Which channels supplied the salt?](bacon-supply-ledger-plan.md) We recorded donor conductivity times volume at each transport substep. At 99, channel 117 supplied 88.5–90.0% of the gross tracer entering 115. At 97, channel 115 contributed 73.0–73.6% of what entered 111. Channel 114 supplied the rest. Almost all the water passing from 94 to 93 came through 111. At 93, 107 and 108 together supplied over 98% of the conductivity load entering the north end of 106. Channel 244 supplied 0.9–1.3%. At the south end, 105 supplied essentially all incoming water. The north end received 56–82% of gross inflow to 106. A small non-channel component at 93 contributed up to 0.14% of north-end inflow. The [ledger](supply.json) keeps residual inputs separate.

3. [Separate mixing points](holland-junction-stagger-plan.md). The 118 and 116 arms share junction 99 in the network. At three easting cuts between 624900 and 625030 m, the conveyance-weighted centers of the connected arms lie **815–898 m apart north to south** on the 2 m bed, over levels 0, 1 and 1.7 m. This measures the side channels near their mouths. It is not a surveyed distance between confluences. The arm of 114 is also north of the model point at 97. We gave 117 and 118 one mixing point, 115 and 116 another. Route the local demand first, then any excess across a link with no extra storage. Keep the original water and the travel time in the existing arms. Test full separation and halfway back to the fully mixed case. The original flow leaving each port still carries exactly its share of total water. Both alternatives increased error on all four starts. The representation omits finite travel on the shared section. Do not deploy it.

Gross shares describe the last local passage at a mixing point. **Do not multiply them to identify the ocean source.** On the Nov 2 start, 218.8 million m³ flowed from 117 into 99 and 221.8 million m³ went back. Even with net water leaving 99 on this arm, the modeled net tracer delivery was positive. That quantity is conductivity times volume, not a measured mass of salt. Next measure the incoming and returning water at the north end of 117 near 102, separate the initial salt inventory from new import, and test freshwater deliveries on the same clock as the Bacon gauge.

## Sutter and Steamboat

[Approach calculation](slough-approach-head-plan.md) · [Horizontal momentum](slough-planar-momentum-plan.md) · [No-draw and moving tide](slough-crossing-current-plan.md)

| Quantity | Sutter | Steamboat |
| --- | ---: | ---: |
| Upstream, downstream, branch channels | 418, 419, 379 | 419, 420, 383 |
| Median approach speed and 5th–95th percentiles (m/s) | 0.450 (0.118–0.617) | 0.431 (0.092–0.607) |
| Median speed continuing past entrance (m/s) | 0.417 | 0.385 |
| Median velocity head (mm) | 10.31 | 9.48 |
| Median decrease in velocity head across fork (mm) | 1.30 | 1.90 |
| Estimated outside bank above center for 200 m chords (mm) | +2.65 | +0.61 |
| Median fall along whole slough reach (mm) | 19.8 | 73.3 |
| Matched quarter hours | 1,323 | 1,327 |
| Sturgeon discharge RMSE (m³/s) | 52.25 | 53.97 |
| DSM2 discharge RMSE (m³/s) | 52.24 | 53.99 |
| Observed upstream readings | 0 | 247 |
| False upstream estimates by Sturgeon | 29 | 35 |

We divided instantaneous main river discharge by the modeled wet area at each end of the junction. All 1,328 post-start quarter hours were used for the speed summaries. These are cross-section averages. We lack simultaneous velocity or pressure measurements at the mouths. DSM2 and Sturgeon on the same [November forcing](../bay_fork_water_20261227/README.md) tie for practical purposes. The discharge test uses transport flow averaged between the two ends of each slough reach. It uses all available readings at each site, a broader clock than the earlier six-gauge study. The instantaneous mouth alone has 28 and 27 false upstream samples.

Velocity head U²/(2g) is a scale for kinetic energy. Along a streamline with little loss, deceleration can recover some of it as higher water level. A junction also turns and separates the flow. Both sloughs turn right while the river turns left. The [bend estimate](https://www.fhwa.dot.gov/engineering/hydraulics/pubs/05114/05114.pdf#page=47) uses U² times half-width divided by gR, with curvature from the heading change. The estimated outer-bank rise ranges from about 1.3 to 7.1 mm at Sutter and 0.26 to 3.0 mm at Steamboat across the 100, 200 and 400 m chord choices. Ideal curvature is a scale check. The straight approach, actual bed, turning water and tide matter to the sign.

![Computed current and local water level at Sutter and Steamboat](fork-current.png)

**What happens with no branch draw?** Hold the upstream river discharge at its typical modeled state. Set net discharge at the distant slough end to zero and let the passing water continue downriver. Local circulation at the opening is allowed. The water surface 85 m down the slough sat *above* the junction center on all three meshes. Restore the original branch discharge and the difference changes sign.

| Branch surface minus junction center in mm | 4 m mesh | 6 m | 8 m |
| --- | ---: | ---: | ---: |
| Sutter, no draw | +3.31 | +3.47 | +3.54 |
| Sutter, historical flow imposed | −3.87 | −4.00 | −4.06 |
| Steamboat, no draw | +4.32 | +4.76 | +5.00 |
| Steamboat, historical flow imposed | −0.25 | −0.49 | −0.78 |

At 6 m resolution, dropping advective acceleration while retaining bed friction changes the historical-flow differences to −0.22 and −0.30 mm. At high speed Steamboat even changes sign across meshes. The upstream difference between the two halves of the main river also does not consistently match the ideal bend estimate. No fixed suction or bend coefficient follows from these maps.

On **20 of 29** false Sutter reversals the Sacramento approach itself ran upstream in the model. On 27 the junction level was rising. Median approach speed at those times was 0.041 m/s, equivalent to just 0.086 mm of velocity head. DSM2 also reversed at all 29. Over the changing four-hour test around the negative-flow snapshot, 10 of 16 matched rising-water samples at Sutter had an imposed upstream mouth flow while all 16 gauge readings were downstream. At Steamboat 13 of 17 were upstream in the imposed flows and 10 in the observations. The next hydraulic test should predict the split with independent stages at the ends, including the timing of the rising tide. The [2014 USGS field work](https://pubs.usgs.gov/publication/ofr20231095/full) describes 10 m surface-velocity maps every 15 minutes. Its [current animation](https://www.usgs.gov/data/tidal-flow-dynamics-sutter-and-steamboat-sloughs-sacramento-san-joaquin-delta-ca-2014) concerns another year. Those maps are a useful independent target if the numerical data and same-date conditions can be recovered.

The planar solver uses a 380 m radius on the connected, fixed wet bed. A staggered velocity grid advances upwind advection, Manning drag and an implicit free surface with depth fixed in the flux operator. It cannot inundate a dry cell or resolve vertical shear. The state 2 m bed covered every active cell, improving on the planned 10 m source. The boundary strips impose arrival and branch discharge and use the difference for bypass. They omit net storage of a rising regional tide. The moving trial changes the discharges on a fixed reference depth. The imposed flows and grid edges make absolute pressure and predicted flow split unsuitable for scoring. We compared both actual forks. A separate symmetric geometry control was not run.

Choose signed approach speed quantiles 0.005, 0.10, 0.50 and 0.90 from modeled flow alone. Start from rest. Use 6,000 seconds per steady run, a 900 second ramp and the final 1,200 seconds for averages. Use 2 seconds per step at 6 and 8 m and 1 second at 4 m. Rest stayed at rest. No negative water depths occurred. The 6 and 8 m comparison retained at least 0.249 m depth. The maximum integrated storage drift was below 0.0001 m³. Arrays in [planar.json](planar.json) include near and far probes and the across-river difference. The time-dependent experiment spins up for one hour before collecting 49 five-minute samples, three hours before to one after the selected clock.

## Mallard marsh storage

[Registered marsh test](mallard-wet-storage-plan.md). We used the [California DWR bed grids](https://data.cnra.ca.gov/dataset/san-francisco-bay-and-sacramento-san-joaquin-delta-dem-for-modeling-version-4-3) at 2 m and [USGS Solano County lidar](https://prd-tnm.s3.amazonaws.com/StagedProducts/Elevation/1m/Projects/CA_SolanoCounty_A23/TIFF/USGS_1M_10_x58y423_CA_SolanoCounty_A23.tif) at 1 m. Grids use NAD83 UTM zone 10N. The lidar is flattened over open water. Use the DWR bed for the channel and lidar above 0.5 m for bank elevations. Keep only ground connected to the channel at each level, within two mapped widths and nearest the appropriate branch. The joint footprints cover 90% of the first corridor and 96% of the second. The test assumes compatible elevation references. The local water-level offset and openings through small levees have not been independently surveyed.

We built storage curves using only water volumes and levels before and at each start. A fraction of the existing volume change goes to the connected bank according to its flooded share of total area. Each axial cell gets the same branch share to respect the water solver's equal volumes. Rising water takes the channel's concentration. Returning water carries the bank's own salt. We sample the mobile channel and recombine both inventories for accounting. This omits lateral travel time, independent marsh stage and changes to throughflow. In the primary case the largest stored shares were 29.5% and 35.9% across the two starts.

| Site and start | Original | Banks | Hold | Prior mean | Days 3–5 original | Days 3–5 banks |
| --- | ---: | ---: | ---: | ---: | ---: | ---: |
| First, Nov 2 | 1.126 | 1.129 | 1.117 | 0.877 | 0.921 | 0.909 |
| First, Nov 19 | 1.092 | 1.087 | 0.345 | 0.705 | 1.197 | 1.204 |
| Second, Nov 2 | 1.614 | 1.615 | 1.008 | 0.951 | 0.845 | 0.840 |
| Second, Nov 19 | 1.607 | 1.603 | 0.534 | 0.570 | 1.442 | 1.437 |

Values are RMSE in practical salinity units. Both full windows at both sites lost to holding steady. Shifting the bank by ±0.15 m or using DWR alone preserved the mixed result. The day-three-to-five benefit at Second Mallard was small but repeated. Leave the operating model unchanged. Check the tide offset and drainage delays against local stage pairs before adding a connection to the hydraulic solver.

## Scope and verification

These are conditional historical replays. September 3, October 3 and November 2 use observed future boundary conditions and 336 hours. November 19 has 332 hours of support and sparse Old River readings. We made no updates from later gauge observations. There is no comparable DSM2 forecast for the salt tests. The discharge comparison uses the original matched historical forcing. We neither inspected future holdouts nor changed the live forecast archive.

All transport controls reproduce the [earlier repaired baseline](../bay_tidal_flux_20261228/README.md). Neutral marsh and staggered trials reproduce the same predictions exactly. The maximum whole-run tracer residual in every experiment was below 0.04 parts per million of the starting inventory. No negative inventory was accepted. Two initial river observers assumed a separate split was present, so the October and November 2 trials stopped. We corrected their bookkeeping and repeated them. Early moving-tide exports failed to encode integer timestamps. We repeated the runs after fixing serialization. Scores and tests use only completed trajectories.

From a repository checkout with Python and NumPy run the following commands inside this directory. The tests also use pytest. Reports use the neighboring studies' archived observations and previous score definitions.

```sh
python check_forks.py
python supply.py --check
python stagger.py --check
python -m pytest -q test_fork_pressure.py
```

For full regeneration work on an isolated copy with the pinned Python and native dependencies, read-only historical input packages and the [previous study's transport build](../bay_channel_shapes_20261228/README.md). Do not overwrite the registered evidence. The private solver inputs are not part of the notebook. Set the module search path to this study, bay_channel_shapes_20261228, bay_tidal_flux_20261228 and the matching project Python and native directories. Generate the grouped limiter with the preceding study's group_limiter.py and put its output before the original Python package for transport only.

1. Stage the pinned geometry extract, display water and overlay references as in the previous survey. Extract the DWR north, Montezuma and Old River grids to t11.tif, t19.tif and t20.tif. The fallback is grid.tif and the 1 m file is solano.tif. See receipts.json for exact files and hashes.
2. Run `make_fields.py PACKAGE CASE` for sep03, oct03 and nov02 using frozen-20261204 and nov19 using nov19-frozen. Run head.py, holland.py and marsh_banks.py. On the staged copy regenerate the arm positions with `python -c "import json, stagger as s; (s.HERE/'arms.json').write_text(json.dumps(s.cuts(),indent=2))"`.
3. Run `patch_flow.py SITE DX` at SUT and SSS with DX of 6 and 8. Run `crossing.py SITE DX flowing closed tide` at these meshes and repeat with only flowing and closed at 4 m. The 4 m results also use a smaller time step.
4. Use `transport_trials.py CASE river control neutral divided connect divided_low connect_low` on all four starts. Use `transport_trials.py CASE marsh control neutral fill higher lower two_m` only in November. Run `check_forks.py --archive` to bundle the compact trajectories. Run `supply.py capture CASE` and `stagger.py run CASE` for each start, then supply.py and stagger.py without arguments. Run station_table.py and atlas_pressure.py to draw the tables and plates.
5. The river logs store two groups of five values per five minutes, for 117 at 99 and 115 at 97. Each group holds incoming water, incoming tracer, outgoing water, outgoing tracer and node mean conductivity. Marsh logs keep bank volume, volume change, bank tracer, tracer change and mobile conductivity for 489 and 490. Control marsh logs are empty. Supply arrays add the water and tracer sent to the specified local target, under the unchanged mixing rule. All time comparisons use matching UTC instants. See [measurements and lead bands](matched.md), [supply balances](supply.json) and [junction sensitivity](stagger.json).

