# New Hope in 1986, why did the water retreat faster?

**Rain accounts for a small part of the change.** Across the two sets of training tiles, the estimated loss accelerated by 6.05 to 8.67 m³/s after 21 March. Adding direct rainfall over the active ground still left an increase of 5.17 to 7.79 m³/s. A pressure-sensitive pump calculation substantially improved the first prediction, then failed on the next one. It used later external measurements, so it does not establish forecast skill.

The [earlier analysis](../delta_flood_front_20261230/README.md) supplies the broad-view comparisons, the original terrain and the critical disagreement in a partial 30 March satellite view. The present [registered study](plan.md) uses independent rain gauges and nearby hourly river observations, then tests a different wavelength from the same overpass. No locations, camera labels, pumps, water levels or operating rules were added to the model.

## How much could rainfall explain?

We used [NOAA daily observations](rain.json) from the five closest eligible stations in the archived [GHCN inventory](https://www.ncei.noaa.gov/pub/data/ghcn/daily/ghcnd-inventory.txt). The survey point was 38.23° N, 121.48° W. The closest site, Lodi, was 21.7 km away. Only Sacramento Airport, 30.7 km away, had all 46 study days after applying the [GHCN measurement rules](https://www.ncei.noaa.gov/pub/data/ghcn/daily/readme.txt). In particular, a missing paper record presumed dry is not a measured zero. Trace marks coded zero were retained. A second request in native units verified every daily metric conversion.

| Approximate interval | Airport rain | Daymet at the survey point | Inferred net removal on the two sets of training tiles |
| --- | ---: | ---: | ---: |
| 14–21 March | 21.3 mm | 21.04 mm | 0.13 and 2.41 m³/s |
| 21 March–6 April | 8.1 mm | 15.47 mm | 8.80 and 8.46 m³/s |
| 6–22 April | 15.0 mm | 18.90 mm | 8.60 and 8.68 m³/s |

We count calendar days after the first date through the last, then divide by actual image-to-image seconds. The [local sensitivity](point.md) was added after seeing the single complete gauge. [Thornton et al., Daymet Version 4 R1](https://doi.org/10.3334/ORNLDAAC/2129) provide daily 1 km estimates. The [point receipt](verified.json) documents the requested year and location. This estimate may use overlapping stations. It left a 5.34 to 7.96 m³/s increase after the rain adjustment.

In the [rain budget](budgets.json) we infer an effective gross removal as preceding net loss plus preceding rainfall over the entire 30.10 km² active tract, with a half-area sensitivity. We debit that removal once and add later rain once. This convention groups pumping, seepage, evaporation and unobserved inflow into a residual. No component is individually measured.

With recorded later rain, errors fell from 459 to 413 on 6 April and from 172 to 153 on 22 April, improving both checkerboard halves on the primary majority label. With no new rain they were 404 and 190. Shifting rain totals one day forward raised the two hindsight errors to 484 and 224. Rain observation time and image time differ, and no daily rule passed every timing sensitivity.

## Could the 30 March picture show actual drainage and refill?

Of 1,017 common cells, 260 had water, then no majority water, then water again under the original QA_PIXEL rule. We did **not** infer a level, rate or pump from the partial image. At each broad 6 April equivalent level, consider those 260 cells only. To turn a wet majority into a dry majority at the least local cost, empty the shallowest wet fine samples first. Stop at half the full cell footprint. The missing volume in those samples is a conditional minimum local refill. Water could have been concentrated elsewhere in the same cell or moved internally. This is not a minimum external inflow.

The [calculation](refill.json) found a refill of 504,595 to 510,484 m³. Over those footprints alone it would require 195 to 197 mm of direct rain, far above both sources. Even collecting rainfall perfectly from every active square metre would require 16.76 to 16.96 mm. Airport and Daymet amounts for 30 March–6 April were 8.1 and 15.47 mm, respectively. However, shifting the dates one day later gives 22.8 and 30.31 mm. Lowering the assumed receiving surface by 0.30 m reduces the catchment requirement to about 8 mm. On the stricter cloud-buffered footprint it is about 5.3 mm at nominal height. A whole-catchment explanation cannot be ruled out.

The two alternative optical tests marked only two and one temporary dry cells. Applying the same arithmetic to the LEDAPS pair gives a much smaller 896 to 928 m³. How the camera classifies water matters more than the difference between the two rain estimates here.

## A thermal check from the same camera

After the [thermal protocol](thermal.md) was registered, we obtained twelve small windows for 21 and 30 March and 6 April. [Landsat surface-temperature products](https://www.usgs.gov/landsat-missions/landsat-collection-2-surface-temperature) include thermal radiance, surface temperature, quality and cloud distance. The [receipts](thermal.json) include each source and scale. The thermal detector sampled nominally at 120 m. The delivered grid is 30 m. The 396 disputed ground cells occupy 303 bins at 120 m. They are spatially correlated.

For each date learn the wet and dry median radiances from only the cells where three earlier optical methods agreed. Train on alternating roughly kilometre-scale tiles and evaluate the remainder, then reverse. Assign the closer class without assuming wet is colder. Require both sensitivity and specificity to reach 70% on each test half. Repeat for temperature. The clear-pixel test on 30 March achieved 99–100% wet detection and 89–92% dry detection against unanimous labels for radiance.

- At the 396 cells where both alternative optical methods disagreed with QA_PIXEL, thermal radiance sided with the wetter pair in **386** cases. With additional cloud clearance it did so in 202 of 206. Surface temperature sided with that pair in 387 of 396.
- The reported temperature quality scale overlapped the classification midpoint at every disputed cell. No cell met the separate strict requirement combining at least 1 km cloud clearance and a temperature quality field no greater than 2 K on the required samples.
- The same-camera checks on adjacent dates had only three and seven cells in the two-against-one category. This study cannot establish a general winner among algorithms. No original label or score was replaced.

## Could river pressure explain the timing?

The [nearby BEN gauge](../new_hope_history_20261230/README.md) is roughly 2.44 km from the mapped historical incident. The [source clock](https://cdec.water.ca.gov/dynamicapp/req/CSVDataServlet?Stations=BEN&SensorNums=1&dur_code=H&Start=1986-02-10&End=1986-05-31) had 168 of 168, 368 of 384 and 310 of 384 unflagged hours in the three intervals. The prior station-specific datum correction was kept. Along a linear storage decline through the broad images, the interior surface never rose above BEN in those 846 hours, even after adding 0.30 m to the interior. [Fixed endpoint tests](stage.json) differ. For example, keeping the higher starting surface throughout the second interval and adding 0.30 m admits some gravity release. This gauge is not a measurement of the actual outlet. Missing hours and the assumed interior trajectory prohibit ruling out real drainage by gravity.

### All fixed decreasing responses

A pump generally moves less water at a greater required lift. We [registered an inverse calculation](lift.md) to ask whether an unchanged relationship could account for all three removal rates. Using the same cells across the four images avoids switching ground between intervals. Therefore these fitted levels differ slightly from the earlier two-date estimates.

On the observed hours, any nonnegative curve that decreases or stays flat as lift rises can be represented by adding constant discharges that stop at successive lift thresholds. The fractions of eligible hours below those thresholds give the three mean discharges. A linear program minimizes the sum of the steps, an idealized minimum required capacity. Residual checks verify the feasible solutions. A second program estimates the least possible worst interval error under an independent 780 ft³/s capacity (22.09 m³/s), taken from the [later Jones Tract emergency comparison](../new_hope_outlet_20261230/README.md).

The [two majority fits](lift.json) with rain included required at least 31.91 and 12.30 m³/s when observed hours represented the intervals. Allowing arbitrary release from zero to capacity during gaps reduced those figures to 14.50 and 9.05. Shifting the proxy clock twelve hours increased the first pair to 58.22 and 18.75. Letting the interior vary anywhere between its bounding heights every hour reduced the minima to the largest required interval means. This last relaxed test gives a lower bound, not a realizable schedule. A unique pump response cannot be recovered.

### Transfer to the next image

The [forward pressure test](pressure.md) uses only the preceding two images to set the initial volume and preceding mean gross loss. Each assumed law fits one scalar to that earlier mean with observed BEN lifts. Neither law sees the next internal water level. Both use later measured BEN and total rain, spread uniformly through the interval, so these are hindsight external inputs.

The constant power rule caps discharge at 22.09 m³/s and reduces it inversely with positive lift. The quadratic pump curve uses the same capacity times the square root of one minus lift divided by the fitted shutoff lift, clipped to the range zero to one. Each hour the simulated volume determines the new interior stage. We limit removal by water actually available.

| Rule using observed later rain | 6 April misses of 2,755 | 22 April misses of 3,024 |
| --- | ---: | ---: |
| Constant prior gross rate | 413 | 153 |
| Capped power, idle during missing hours | 328 | 315 |
| Capped power, capacity during missing hours | 285 | 317 |
| Quadratic, idle during missing hours | 114 | 253 |
| Quadratic, capacity during missing hours | 123 | 160 |

The [quadratic calculation](pressure.json) captured much of the first acceleration, with inferred shutoff lifts of 0.88 and 1.04 m. It worsened the second result under both missing-data tests. There were 74 missing hours that time. Halving the step changed the last two rows by at most two misses on the central majority test. The failure on the later date prevents transfer. No date-specific operation, outlet or setting is proposed.

## Reproduction

Use the project's geospatial Python environment with SciPy. The public EVENT and OPTICAL caches are described in the [previous acquisition guide](../delta_flood_front_20261230/README.md). EVENT includes the three BEN files. INVENTORY is the original [GHCN metadata cache](../delta_island_pump_20261230/README.md) file. Choose a private WORK folder outside the repository. The first commands request public data only if missing. The original station inventory and scenes must match their hashes.

```bash
D=tools/validation/delta_flood_scenes_20261230
F=tools/validation/delta_flood_front_20261230
O=tools/validation/new_hope_outlet_20261230
N=tools/validation/new_hope_history_20261230
export PYTHONPATH="$PWD/$F:$PWD/$O:$PWD/$N:$PYTHONPATH"
export OPENBLAS_NUM_THREADS=1 OMP_NUM_THREADS=1
mkdir -p "$WORK"
python "$D/precip.py" "$INVENTORY" "$WORK" fetch
python "$D/point.py" "$WORK"
python "$D/infrared.py" "$EVENT" "$WORK" fetch
```

Run the remaining steps offline.

```bash
python "$D/forcing.py" "$EVENT" "$INVENTORY" "$WORK" "$OPTICAL"
python "$D/thermal.py" "$EVENT" "$OPTICAL" "$WORK"
python "$D/lift.py" "$EVENT"
python "$D/pressure.py" "$EVENT"
python "$D/verify.py" "$EVENT" "$WORK"
```

The [source checks](checks.json) and [verification](verified.json) bind the earlier evidence, rain data, hypotheses and outputs. The inverse tests exercised five synthetic controls. All 144 forward withdrawal budgets reconciled to within 0.000002 m³. Offline reruns reproduced the numerical records. The most useful missing evidence remains simultaneous inside and outside stages at actual outlets, together with dated discharge or pump operation.
