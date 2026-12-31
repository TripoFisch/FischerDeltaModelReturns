# What happens underneath the channel average?

**The deep San Pablo channel still loses accuracy when we redistribute the cooling.** One wind-driven method reduced the twelve-hour upper-group discrepancy from 0.179 to 0.124°C. Below it, the bottom group went from 0.147 to 0.201°C. The column average concealed these opposing changes.

The [temperature profile report](delivery.json) compares reconstructions to the originating NOAA forecast, using fixed currents and starting water properties. It tests six controls and six new treatments, including a solar alternative for each. To claim that any method is closer to the Bay, we need independent temperature measurements through the water column.

## Twelve hours of transport

Values are root mean square temperature differences in °C. Each column counts by its final water volume. Smaller is closer to the original forecast. The first table compares depth means. The second compares the four separate groups at matching depths before averaging the squared differences. The analogous surface, bottom and profile results are recorded for all 23 overlapping masks.

| Depth mean | Hold | No heat | Surface | Mixed | Entrainment | Wind work | Thermal response |
| --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| All supported water | 0.160 | 0.134 | 0.104 | 0.106 | 0.106 | 0.106 | 0.106 |
| San Pablo corridor | 0.302 | 0.203 | 0.165 | 0.166 | 0.166 | 0.166 | 0.160 |
| San Pablo depths of 1.6 m or less | 0.274 | 0.425 | 0.188 | 0.171 | 0.171 | 0.171 | 0.115 |
| San Pablo depths of 10 m or more | 0.307 | 0.124 | 0.130 | 0.131 | 0.131 | 0.131 | 0.145 |
| Eastern survey corridor | 0.159 | 0.089 | 0.060 | 0.053 | 0.054 | 0.054 | 0.053 |

| Through the whole profile | Hold | No heat | Surface | Mixed | Entrainment | Wind work | Thermal response |
| --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| All supported water | 0.165 | 0.160 | 0.151 | 0.138 | 0.138 | 0.138 | 0.138 |
| Shallow San Pablo | 0.275 | 0.447 | 0.358 | 0.241 | 0.241 | 0.241 | 0.208 |
| Deep San Pablo | 0.308 | 0.147 | 0.152 | 0.152 | 0.152 | 0.152 | 0.164 |
| Eastern survey corridor | 0.166 | 0.097 | 0.126 | 0.065 | 0.062 | 0.062 | 0.062 |

The same method did not win for both summaries. Across all supported water the simple surface source gave the smallest depth-mean discrepancy, yet performed worse through depth than spreading the same heat over all four groups. In the east the surface treatment improved the mean and worsened the profile. The wind methods improved both. These tradeoffs matter for near-surface conditions and for organisms in deeper water.

## Why the two reaches differed

The modeled mean starting density difference from bottom to top was 0.011 kg/m³ in the deep San Pablo core. Its first archived wind speed averaged 9.75 m/s. In this nearly uniform water both wind methods gave the bottom group almost its quarter share of the heat, averaging 24.1% for entrainment and 24.5% for wind work. The deep channel’s average thermal shift went from 0.039°C too warm with no heat source to 0.058°C too cold with either wind treatment. Under the same rules the eastern corridor had 0.763 kg/m³ density contrast and 5.10 m/s wind. Entrainment put 42.0% of the heat in the upper group and 16.8% in the bottom. The eastern profile and its upper and lower groups were each closer to the source.

The independent thermal response changed the size of the cooling. Shallow San Pablo lost 101 W/m² on average compared with 83 W/m² from the constant initial forecast rate. Its warm shift fell from 0.418°C with no heat source to 0.036°C. The deep core lost 122 W/m² compared with the original 99 W/m² and ended 0.089°C too cold. The response cannot be adopted on the strength of the shallow improvement.

## Other losses and checks

* With equal plan-area weighting, the thermal response improved the all-water depth mean from 0.200°C unheated to 0.139°C. The deep San Pablo result worsened from 0.130 to 0.145°C.
* Including the C30 solar estimate brought the deep San Pablo entrainment result back to 0.121°C. It worsened the shallow result from 0.171 to 0.348°C, behind the 0.274°C hold. Holding was better than every moving depth-mean treatment over all boundary volumes, the San Pablo corridor boundary and South Bay.
* In the middle four-hour restart, entrainment increased the eastern depth-mean discrepancy from 0.0371 to 0.0419°C and the San Pablo core discrepancy from 0.1030 to 0.1068°C. In the final four hours the thermal response with estimated solar heat lost to the unheated treatment in all 23 overlapping masks. Group counts do not represent independent forecast events.
* The salt and unheated fields were identical to the preceding controls. Energy input was preserved within the specified numerical tolerance for the redistribution cases. The alternative temperature response recorded all additional heat separately. The paired numerical runs yielded identical report bytes.

**Decision.** Retain the pressure and atmosphere calculations as diagnostics. Obtain hourly net and shortwave flux, wind with known reference height, and temperatures through the fast core and adjacent flats before changing forecasts. This study does not support a depth switch keyed to one reach. The original unresolved water and exterior composition uncertainties remain.

## How depth and heat were treated

The [registered plan](PLAN.md) uses the same 31 December 2026 03:00 UTC SFBOFS forecast, 04:45 issue, availability at 06:37:35, and pressure transfers as the [original heat experiment](../bay_pressure_heat_20261231/README.md). The continuous test runs from 07:00 to 19:00 UTC. The three four-hour runs use their own starting profiles at 07:00, 11:00 and 15:00. No ending temperature enters its own calculation. These are numerical tests against the source forecast. They provide no estimate of skill at a real thermometer.

Four equal groups cover the original 20 sigma layers from surface to bed. The original currents, vertical water transfer and pressure-volume adjustment are fixed. Each starting density profile is calculated from the local starting temperature and salt using the equation of state in [the temperature module](../../../python/fdmr_plugins/temperature.py). The wind is the 07:00 speed from each original face, distributed by the plan area contributing to its pressure volumes. The forecast metadata specify metres per second and omit height. We used the speeds as 10 m proxies in the module’s drag law. Neither the evolving wind nor cloud cover is known here.

Each treatment follows exactly the same hydrodynamic steps. Positive heat enters the water. The surface and mixed controls deposit all heat in the top group or distribute it by thickness. The following alternatives distribute or modify the source.

* **Entrainment.** Begin with the wind friction velocity and the overlying depth. For stable interfaces use the project Kraus–Turner velocity scale with the density difference between all overlying water and the next group. Multiply elapsed time by that rate and divide by the next group’s thickness. Convert the result to a fraction between zero and one using exponential approach. Treat an unstable or neutral interface as accessible. Multiply the consecutive fractions from the top. Distribute heat by accessible thickness and normalize the weights to conserve the entire input.
* **Wind work.** Compute the potential energy needed to homogenize every successively deeper group of layers. Retain the greatest positive barrier above each depth. Compare elapsed wind work per unit area with that barrier. Fractions of the column able to reach each depth lie between zero and one. Their differences weight mixing to distinct depths. A zero barrier has full access. The surface-only, mixed and wind-based distributions all receive the same total heat.
* **Thermal response.** Use the entrainment weights, but allow the heat rate to change as the upper layer warms or cools. Anchor the water term at the first 07:00 upper-group temperature. At fixed atmosphere and wind, the derivative of the project’s evaporative, sensible and outgoing longwave losses gives the conductance in W/(m² K). Evaluate the heat term implicitly at the updated upper temperature. This stabilizes the local response. A different total heat input here is intentional and recorded.

The [implementation](penetration.py) holds initial density, reference depth and wind fixed through each run. Accessibility changes with elapsed time and is sampled at each half-hour midpoint. Heat divided by the current layer volume changes the temperature. Each alternative is repeated with and without the [C30 solar estimate](../shallow_bay_heat_wind_surface_mixing_c30_20261208/run_c30.py). The test changes atmospheric heat delivery only. It does not recompute buoyancy, turbulent exchange of salt, momentum or the unresolved exterior water composition.

## Reproduction

Use the Python standard library from the model repository root for the offline check. It loads both the earlier heat report and its fixed water and concentration controls.

```sh
python -IB tools/validation/bay_pressure_penetration_20261231/verify.py
```

A full reproduction uses the same frozen receipts and environment as the [earlier transfer study](../bay_pressure_march_20261231/REPRODUCE.md) and a fresh empty OUT directory. The [eleven small tests](check_depth.py) verify limiting density and wind conditions, water and scalar conservation, the heat derivative against the project implementation, the implicit source and the difference between layer and column errors.

```sh
set -eu
v="$PWD/tools/validation"
study="$v/bay_pressure_penetration_20261231"
survey="$v/bay_strait_20261229/sections.json"
export PYTHONPATH="$study:$v/bay_pressure_heat_20261231:$v/bay_pressure_march_20261231:$v/bay_resolved_corridors_20261231:$v/gate_resolved_faces_20261231:$v/native_coast_mortar_20261231:$v/delta_bay_reference_flux_20261231:$v/delta_bay_linear_depth_20261231:$v/delta_bay_coupling_20261231:$PWD/python:$PWD/tools:${PYTHONPATH:-}"
export OPENBLAS_NUM_THREADS=1 OMP_NUM_THREADS=1 MKL_NUM_THREADS=1
python -BPs "$study/check_depth.py"
python -BPs "$study/delivery.py" "$FIRST" "$DATA" "$GEOMETRY" "$RAW" "$survey" "$OUT/delivery.json"
python -IB "$study/verify.py" "$OUT"
cmp "$OUT/delivery.json" "$study/delivery.json"
```

[Notebook record](../../../docs/lab-notebook/entries/bay-pressure-penetration-20261231.json)
