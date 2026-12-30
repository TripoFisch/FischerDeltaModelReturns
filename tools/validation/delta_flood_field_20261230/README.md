# A wetting front on three measured beds

A moving calculation matters here. The conservative two-wave method cut average absolute depth error from **18.64 to 15.54 mm** relative to a one-dimensional reduction of the semi-implicit floodplain equations. It also reduced wrong wet or dry labels from 64 to 23 in 765 matched samples. The largest outstanding issue was what happened after the water crossed a raised obstacle.

This is a controlled laboratory test, independent of the [New Hope field outlines](../new_hope_history_20261230/README.md). It uses an offline numerical reduction. No native model score, forecast, physical setting or channel connection changed.

## Scope and sources

Read the [preregistered question](plan.md), [flume protocol](design.md) and [field protocol](east.md). The [preceding Twitchell meter study](../delta_island_pump_20261230/README.md) could resolve weekly pump volumes, yet the three modern monitoring sites supplied water quality alone. [Deverel and colleagues](https://escholarship.org/uc/item/4q340190) describe measurements of Twitchell groundwater, ditch flows and main drainage. The search did not recover their matched gate operations, basin levels and all hydraulic inputs as an open time series. The initial Army Corps [dry-bed experiment](https://www.erdc.usace.army.mil/Locations/CHL/AdH/Dry-Bed-Dam-Break/) returned HTTP 403 from the compute guest. The [CADAM sill catalogue](https://scott-jeffers.github.io/benchmark1d2d/tests/A2L-020.html) listed its measured series as pending. Neither entered the test.

**Measurement credit.** Foad Vosoughi, Mohammad Reza Nikoo, Gholamreza Rakhshandehroo, Jan Franklin Adamowski, Nasrin Alamdari, Amir H. Gandomi and Malik Al-Wardy (2021), [Mendeley Data, version 3](https://data.mendeley.com/datasets/64sy6w5vkz/3), [CC BY 4.0](https://creativecommons.org/licenses/by/4.0/). We converted the clear-water tables to metres, computed local depths and derived errors. The [source hashes](sources.json) identify the data, apparatus paper and local equations. The source documents are outside this repository.

[Vosoughi et al., experimental apparatus, pp. 4–8 and 15–16](https://opus.lib.uts.edu.au/bitstream/10453/169093/2/Downstream%20semi-circular%20obstacles%27%20influence%20on%20floods%20arising%20from%20the%20failure%20of%20dams%20with%20different%20levels%20of%20reservoir%20silting.pdf#page=4) describe the 0.30 m wide, nominally 6 m horizontal channel. A 1.52 m long reservoir initially holds 0.30 m of water. The bed downstream is dry. The initial volume is 0.1368 m³. They also report a 4.5 m downstream reach, 0.02 m longer by addition. We retain 6 m total throughout. The rectangular, smooth channel has either a flat base or a full-width semicircular hump of radius 45 or 75 mm centred at x = 2.52 m. All three cases use the same geometry conventions.

## What is being compared

The [source floodplain solver](../../../crates/fdmr-math/src/shallow2d.rs) has explicit and semi-implicit staggered-grid options. The installed Python network interface does not supply the independent initial level discontinuity and every cell trajectory needed here. The [standalone calculation](flume.py) restricts the interior face equations to a laterally uniform channel. It uses direct tridiagonal pressure solution, no wind or drag, a reflecting upstream wall and extrapolated outward flow at the open downstream end. This simplifies the three-dimensional free outlet and gate. It omits sidewall shear, vertical acceleration, spray and aeration.

- In the staggered methods the pressure gradient accelerates face velocities. First-order advection takes its difference on the upstream side. The flux uses donor depth and cannot withdraw more than a cell holds. The semi-implicit branch uses end-level weight 0.55 and the project's 10 mm depth cutoff. A separate 1 mm trial checks just that cutoff.
- The alternative is a Harten–Lax–van Leer (HLL) finite-volume approximation. It advances depth and discharge together. At each face the method reconstructs depth above the higher bed and restores the hydrostatic pressure difference on each side. A dry receiving cell can be wetted by the advancing wave. Each calculation tracks discharge out of the channel.
- For the instantaneous-pool comparison, each time step sampled uses exactly the corresponding moving method's remaining volume. Spread it to one level over the same terrain. The pool is a diagnostic of lost spatial information. For a second control, run the dynamic calculation on a flat bed and compare to the raised-bed observations away from the obstacle.
- Use all 20 locations and 15 measured times from 0.04 to 6 seconds for each case. The common primary set omits three locations over the larger hump in every experiment, leaving 17 stations and 255 station-times per bed. The [station table](stations.json) still includes every site. The [complete scores](scores.json) also give all-point results, treating the reported heights as free surface relative to the flat base and clipping negative depth over the hump. This convention is uncertain during dry intervals.
- Compare interpolated water level at each station minus local bed. Wet means depth above 10 mm. First arrival is the first **sampled** wet time at each of nine downstream primary stations, with no interpolation between images. Times become as much as one second apart. The cameras ran at 50 frames per second. The rulers' ±1 mm nominal precision does not bound all measurement, registration or timing errors.

## What improved and what failed

| Bed | Semi-implicit depth MAE | HLL depth MAE | Pool with semi-implicit volume | First wet sample MAE, semi-implicit → HLL |
| --- | ---: | ---: | ---: | ---: |
| Flat | 13.94 mm | 9.34 mm | 70.09 mm | 0.651 → 0.047 s |
| 45 mm hump | 19.99 mm | 17.61 mm | 74.53 mm | 0.653 → 0.116 s |
| 75 mm hump | 21.98 mm | 19.68 mm | 78.23 mm | 0.478 → 0.207 s |

All 27 primary downstream arrivals were observed and simulated. In the higher-hump test, HLL reached the first wet sample 0.171 s early on average. The semi-implicit result arrived 0.478 s late. Mean absolute error in the **sampled peak** rose from 20.66 to 23.98 mm for the small hump and from 25.34 to 26.32 mm for the large one. Improving arrival did not fix peak height.

Including the hump reduced HLL error over the common stations from 19.57 to 17.61 mm for the smaller rise and from 21.66 to 19.68 mm for the larger. At the four stations beyond the crest zone, it **increased** error from 11.75 to 14.07 and from 11.26 to 17.19 mm respectively. These data expose a residual problem downstream. They do not justify erasing measured terrain.

Across beds, the explicit staggered method gave 20.44 mm. Lowering the semi-implicit cutoff gave 18.52 mm versus 18.64 mm, with a regression on the higher hump. The much larger HLL gain involves differences in equations, fluxes and time stepping. It cannot be assigned to a single cause.

The [checks](verified.json) include 72 combinations of three beds, four methods and six numerical or release controls. Mean HLL errors on 20, 10 and 5 mm grids were 15.10, 15.54 and 15.77 mm. Halving the step on the central grid gave 15.51 mm. Finer resolution did not remove the observations' mismatch. Delaying the entire opening by 0.08 or 0.16 s gave 13.91 and 14.98 mm, compared with 17.30 and 18.51 mm for semi-implicit. These bounds use the reported range of **lift duration** as a sensitivity. Neither reproduces a measured opening trajectory. The primary comparison always opens at time zero.

The still-water controls cover a submerged hump and a partly dry barrier. A separate flat, dry-bed Ritter solution at 0.30 s checks the early rarefaction before reflection. Results include the moving fan error and 10 mm front position. All runs retained finite depth, no negative depth beyond roundoff, and volume closure including the open outlet within 10⁻⁹ m³. This does not validate a field flood extent, a pump schedule, or a coupled numerical implementation.

## Next decision

Keep the HLL result as a reason to test conservative momentum locally on a floodplain front. Require an independent test of the downstream peaks, stable transfer across a change of scheme, and exact closure of water and tracer budgets before considering any operational change. The static-pool error from rapid gate release should not be extrapolated to slowly equilibrating ponded water.


## What a real Delta pond can tell us

The [USGS East Pond study](https://pubs.usgs.gov/of/2003/ofr03378/ofr03378.pdf#page=24) at Twitchell Island combined pressure-derived storage over a fixed 260,487 ft², metered inlets and flumed outlets with atmospheric contributions. The authors started their budget after a perimeter leak was repaired. This was a shallow flooding demonstration with siphoned river water. It supplies neither a pump operating rule nor an emergency drainage test.

For the screened means in [Table 8](https://pubs.usgs.gov/of/2003/ofr03378/ofr03378.pdf#page=50), 0.47 ft³/s in and 0.21 ft³/s out leave 0.26 ft³/s, or 636 m³ per day. Adding that entire difference to storage amounts to 26.3 mm per day. The magnitude of the printed mean storage term is only 0.01 ft³/s, about 1 mm per day. Mean residual seepage is 0.26 ft³/s. The signed sum balances within a 0.02 ft³/s allowance for four terms rounded to hundredths. Seepage is computed from the other terms, so the agreement is an accounting check.

The [audit](east.json) flags two of 170 extracted numeric rows that fail that rounding bound. On 3 October 2000 the extracted terms sum to 0.76 ft³/s but the residual reads 0.68 ft³/s. Numeric rows alone do not establish complete 24-hour, in-range coverage. Keep the published screened summary only. Withhold both daily tests and carrying a residual forward until the day flags and source values can be verified.

## Reproduce

Use Python with NumPy, SciPy and pypdf. Set CACHE to a new private directory outside the repository. Run the first two scripts to obtain public documents and the last two offline to regenerate the evidence.

```bash
D=tools/validation/delta_flood_field_20261230
mkdir -p "$CACHE"
python "$D/measure.py" "$CACHE" fetch
python "$D/east_source.py" "$CACHE"
python "$D/verify.py" "$CACHE"
python "$D/east.py" "$CACHE"
```
