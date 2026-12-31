# Surface heat explains much of the shallow temperature discrepancy

Including the archived nighttime cooling reduced the twelve-hour temperature difference in shallow San Pablo Bay from **0.425°C to 0.188°C**. Spreading the same heat through the vertical groups gave 0.171°C. The identical surface treatment slightly worsened the deep channel. The test reproduced the original numerical forecast. Independent readings are still needed to establish whether it improves forecasts of the Bay.

## Which input was available?

The complete 07:00 UTC forecast profile on 31 December 2026 contains heat fluxes in watts per square metre. The later archived ranges miss all five heat fields. Their exact byte support is in the [input check](surface.json). No new forcing was retrieved.

At 07:00 the incoming shortwave field was zero at every node. The stored net flux matched the sum of sensible, latent and longwave fluxes to within 0.000031 W/m². The area-weighted net flux was −83 W/m² in the shallow San Pablo corridor, −99 W/m² in its deep core and −97 W/m² in the eastern corridor. The declared orientation here is positive into the water. Inverting all signs was a separate failure check because the original variable did not name a positive direction. The initial heat terms were held steady throughout the test. They are a proxy for later forcing.

The [earlier study](../bay_pressure_march_20261231/README.md) gives the current and volume calculation. The same forecast supplies all currents and comparison properties. It was issued at 04:45 UTC and available by 06:37:35. One unbroken run starts at 07:00 and ends at 19:00 UTC. Three separate four-hour runs start at 07:00, 11:00 and 15:00. Each begins with its own original state. Formulae use the [Sturgeon heat module](../../../python/fdmr_plugins/temperature.py) and the [C30 shortwave assumption](../shallow_bay_heat_wind_surface_mixing_c30_20261208/run_c30.py). No air or water observations are being scored.

## Temperature after twelve hours

Values are root mean square differences in °C from the original forecast’s depth mean. The weights are final water volumes. All moving cases below use four vertically coupled groups, with the original salt and flow. Surface and mixed describe where the net rate enters. Sun adds a solar estimate using C30’s fixed 0.22 cloud fraction. That fraction is a scenario, with no local cloud observations.

| Area | Hold | No heat | Surface | Mixed | Surface with sun | Reversed sign |
| --- | ---: | ---: | ---: | ---: | ---: | ---: |
| All supported water | 0.160 | 0.134 | 0.104 | 0.106 | 0.112 | 0.207 |
| Interior | 0.160 | 0.133 | 0.103 | 0.105 | 0.111 | 0.205 |
| San Pablo survey corridor | 0.302 | 0.203 | 0.165 | 0.166 | 0.208 | 0.281 |
| San Pablo depths of 1.6 m or less | 0.274 | 0.425 | 0.188 | 0.171 | 0.370 | 0.705 |
| San Pablo depths of 10 m or more | 0.307 | 0.124 | 0.130 | 0.131 | 0.120 | 0.182 |
| Eastern survey corridor | 0.159 | 0.089 | 0.060 | 0.053 | 0.040 | 0.214 |
| Suisun and Carquinez | 0.154 | 0.104 | 0.075 | 0.071 | 0.063 | 0.239 |

The same signed surface heat reduced the whole-area difference from 0.200 to 0.145°C when each square kilometre counted equally. Holding was at 0.179°C. The conclusion also held with one depth mean, with the water-weighted discrepancy falling from 0.125 to 0.100°C. In both depth treatments the surface hypothesis lost to unheated transfer in the deep San Pablo core. Holding beat every moving four-group treatment for the twelve-hour temperature over South Bay, all boundary volumes, and the San Pablo corridor boundary itself.

The common warm shift in shallow San Pablo fell from 0.418°C to 0.141°C with surface cooling and 0.100°C with mixed cooling. The C30 sun estimate reached 303 W/m² there at 19:00 UTC. Adding it pushed the shift back to 0.350°C. Solar input helped some deep and eastern results. That contrast does not establish the actual irradiation.

## Can a heat estimate transfer to another reach?

The [registered test](PLAN.md) estimated an effective heat rate from the preceding four hours. Each estimate used only interior volumes. The rate minimizes the volume-weighted squared difference between the prior source temperature and the prior unheated reconstruction plus the response to a uniform flux. For the solar variant we removed the prior solar response first. The estimated rates can include unresolved advection, mixing and pressure errors. They are not readings from a weather station.

| Prior UTC interval | All interior, W/m² | San Pablo interior, W/m² | Eastern interior, W/m² |
| --- | ---: | ---: | ---: |
| 07:00–11:00 | −83.2 | −79.2 | −77.2 |
| 11:00–15:00 | −64.2 | −53.7 | −37.2 |

Applying only the preceding eastern rate in shallow San Pablo reduced the second four-hour difference from 0.125 to 0.071°C and the last from 0.250 to 0.199°C. Applying the preceding San Pablo rate in the eastern corridor worsened the second difference from 0.0371 to 0.0379°C, then improved the last from 0.0360 to 0.0254°C. Adding the solar estimate to the transferred rate in the last interval raised those final differences to 0.403°C in the San Pablo shallows and 0.064°C in the eastern corridor. All effects are in the [full report](forcing.json). Neither the first four hours nor the continuous twelve-hour case used a rate obtained from later forecast temperatures.

## Checks and limits

The solver evolves independent responses to the starting property, one watt per square metre, the initial heat field and the solar field. This is linear because the hydrodynamic rates and unresolved-water assumption are fixed. Every contribution enters as power times time divided by the project volumetric heat capacity of 4,186,000 J/(m³ K). The source and unresolved-water terms stay separate. Earlier and future property hashes chain through each restart. The unheated temperature and salt fields match the previous control byte for byte.

A check that truncated elapsed seconds first rejected the valid initial clock. The numeric time in the archived file is 0.238 microseconds before its exact UTC text. We now check the text against the requested instant and require the numeric clock to agree to within one microsecond. Both complete runs then returned identical reports.

**Decision.** Keep explicit surface heat exchange under investigation. Obtain time-varying fluxes and validate temperatures through depth before any change. The deep-channel loss, changing effective rate, sensitivity to sunlight, incomplete lateral water budget and single issue all matter. This is no claim about gauge accuracy or a win over NOAA.

## Reproduce the comparison

The offline verifier uses this study’s two reports and the [prior control](../bay_pressure_march_20261231/common.json).

```sh
python -IB tools/validation/bay_pressure_heat_20261231/verify.py
```

For complete reproduction use the [fixed input contracts](../bay_pressure_march_20261231/REPRODUCE.md) for FIRST, DATA, GEOMETRY, RAW, the Python environment and a fresh empty OUT directory. The [ten small checks](check_heat.py) cover heat, response linearity, original transfer equivalence, sign, solar geometry, source support and time isolation.

```sh
set -eu
v="$PWD/tools/validation"
study="$v/bay_pressure_heat_20261231"
survey="$v/bay_strait_20261229/sections.json"
export PYTHONPATH="$study:$v/bay_pressure_march_20261231:$v/bay_resolved_corridors_20261231:$v/gate_resolved_faces_20261231:$v/native_coast_mortar_20261231:$v/delta_bay_reference_flux_20261231:$v/delta_bay_linear_depth_20261231:$v/delta_bay_coupling_20261231:$PWD/python:$PWD/tools:${PYTHONPATH:-}"
export OPENBLAS_NUM_THREADS=1 OMP_NUM_THREADS=1 MKL_NUM_THREADS=1
python -BPs "$study/check_heat.py"
python -BPs "$study/forcing.py" "$FIRST" "$DATA" "$GEOMETRY" "$RAW" "$survey" "$OUT/forcing.json"
python -IB "$study/verify.py" "$OUT"
cmp "$OUT/forcing.json" "$study/forcing.json"
cmp "$OUT/surface.json" "$study/surface.json"
```

[Notebook record](../../../docs/lab-notebook/entries/bay-pressure-heat-20261231.json)
