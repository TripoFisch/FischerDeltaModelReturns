# Can we preserve the original bottom temperature?

**No tested physical treatment kept the deep San Pablo bottom intact.** Even with no added vertical diffusion, moving water carried some of the surface cooling to the deepest group. Limiting mixing by the time water stayed in a cell reduced the bottom discrepancy only a little. Forcing the bottom to stay exactly unchanged required moving heat back and forth artificially.

The comparison is with corresponding layers of the original NOAA forecast. This measures how well the smaller representation reconstructs that forecast. There are no independent thermometer readings in this experiment.

## What the channel average hid

The table gives root mean square differences in °C after twelve hours. Each comparison uses final water volumes on the same supported area. A depth mean averages temperature within each column before taking differences. A profile compares each of the four groups at its own depth. Smaller is closer to the source.

| Deep San Pablo, 150 supported volumes | Depth mean | Whole profile | Upper group | Bottom group | Bottom change from unheated |
| --- | ---: | ---: | ---: | ---: | ---: |
| Hold the starting temperatures | 0.3075 | 0.3076 | 0.3035 | 0.3098 | — |
| Unheated transfer | 0.1237 | 0.1471 | 0.1793 | 0.1470 | 0.0000 |
| Surface heat, advection alone | 0.1302 | 0.1519 | 0.2097 | 0.1479 | 0.0057 |
| Equal heat by thickness | 0.1309 | 0.1520 | 0.1245 | 0.2017 | 0.0931 |
| Diffusion from wind and bed stress | 0.1313 | 0.1515 | 0.1218 | 0.2023 | 0.0917 |
| Diffusion without bed stress | 0.1314 | 0.1509 | 0.1209 | 0.2011 | 0.0902 |
| Diffusion with limited exposure | 0.1312 | 0.1494 | 0.1215 | 0.1981 | 0.0859 |
| Artificially restore the bottom after diffusion | 0.1314 | 0.1425 | 0.1184 | 0.1470 | 0.0000 |

The final column compares each result to the unheated calculation at the same locations. The other columns compare to the temperatures in the originating forecast. Those are separate questions. The artificial treatment appears to improve the whole profile but fails the physical test below.

## Where the energy went

In the San Pablo core, limiting exposure reduced mean estimated diffusivity from 0.0190 to 0.0124 m²/s. The surface and bed exposure times averaged about 26 and 37 minutes respectively. The upper group benefited from cooling. The lower group still moved too far. The following budget follows the added temperature in the bottom group. Values are watts per square metre, averaged over the core and the full twelve hours. Negative values cool the water.

| Contribution to bottom change | Advection alone | Diffusion | Limited exposure |
| --- | ---: | ---: | ---: |
| Horizontal transport | −0.49 | −6.11 | −7.32 |
| Vertical water transport | −1.24 | −0.86 | −0.89 |
| Unresolved exterior water | +0.00 | +0.01 | +0.01 |
| Explicit diffusion | 0.00 | −25.06 | −21.80 |
| Net change | −1.73 | −32.02 | −30.00 |

The original surface rate was −99.25 W/m² in all three cases. The vertical water term in the first column explains why the bottom temperature can change without explicit diffusion. In the limited case, diffusion still supplied most of the net bottom cooling. The horizontal contribution grew enough to offset part of the gain.

**What it cost to hold the bottom fixed.** With advection alone, keeping the deepest group unchanged required an additional transfer averaging 2.51 W/m² in magnitude. About 6.7% went against the prevailing temperature gradient. With full diffusion active, repeatedly undoing changes at the bottom required 1,272 W/m² of gross internal transfer, 12.8 times the magnitude of the prescribed surface cooling. About 30.4% of that transfer would have moved heat from cooler to warmer water. The gross amount counts the same heat again when it circulates. It is not an additional atmospheric source. Both artificial treatments conserve the column total by construction, and both override heat carried by real water transfers in the numerical control.

## Did the same physics help elsewhere?

The limited-exposure calculation improved the whole profile in the shallows, the eastern survey corridor and across the supported water. The adverse deep result matters even though it is small in the wider average.

| Area | Unheated profile | Limited profile | Unheated bottom | Limited bottom |
| --- | ---: | ---: | ---: | ---: |
| All 6,916 supported volumes | 0.160 | 0.134 | 0.131 | 0.133 |
| San Pablo depths of 1.6 m or less | 0.447 | 0.218 | 0.247 | 0.131 |
| San Pablo depths of 10 m or more | 0.147 | 0.149 | 0.147 | 0.198 |
| Eastern survey corridor | 0.097 | 0.065 | 0.083 | 0.062 |

* **Weighting.** The area-weighted depth-mean difference fell from 0.200 to 0.145°C over supported water and from 0.427 to 0.166°C on the San Pablo shallows. It rose from 0.130 to 0.133°C in the deep core.
* **Independent starts within the same forecast.** In the deep core, limiting exposure worsened the bottom comparison from 0.067 to 0.077°C in the first four-hour run and from 0.187 to 0.206°C in the second. It improved the last run from 0.131 to 0.120°C. All three runs share one originating forecast. They are not independent forecast events.
* **Solar sensitivity.** Adding estimated sunlight improved the limited calculation's deep-channel depth mean to 0.122°C but left the bottom at 0.187°C. On the shallow corridor the depth mean worsened to 0.348°C, behind the 0.274°C hold. In the last four hours, the solar version of limited diffusion lost to unheated transfer in the depth mean in every one of the 23 overlapping masks.
* **Other failures.** Over twelve hours, holding the starting temperatures beat the moving physical alternatives for the depth mean along the San Pablo boundary, along the overall study boundary and in South Bay. Even where the average improved, the lowest layer could lose.
* **Conservation.** Both independent numerical runs reproduced the same report bytes. The maximum relative whole-system heat and scalar imbalance after accounting for the surface input and unresolved exterior transfer was below 2 × 10⁻¹⁵. The separate bottom accounting error stayed below 2 × 10⁻¹⁴ on its normalized scale. The implicit exchange created no new extrema. The original salt and unheated fields retained the earlier hashes.

**Decision.** Do not enforce a fixed bottom or promote this diffusion estimate. The actual depth-resolved currents and diffusivity, time-varying air-water exchange and temperature profiles remain priorities. A measured bottom current and temperatures at several depths during both flood and ebb would help separate heat arriving horizontally from heat arriving by mixing.

[Registered plan](PLAN.md) · [Stress and velocity input checks](input.json) · [Initial heat](constant.json) · [Solar sensitivity](sun.json)

## The test

We used the [same archived forecast](../bay_pressure_heat_20261231/README.md), pressure volumes and four depth groups as the [wind and density comparison](../bay_pressure_penetration_20261231/README.md). Starting at 07:00 UTC on 31 December 2026, we followed the 03:00 SFBOFS issue for twelve hours. The Sturgeon issue had become available at 06:37:35. Three additional four-hour runs began at 07:00, 11:00 and 15:00. Each restart used its own original starting properties. No later concentration was available to the time integration.

**Reference and support.** The comparison temperatures are originally forecast water temperatures at corresponding depths. No observed station readings were used. The water footprint contains 6,916 complete pressure volumes. Its 23 overlapping masks include the full water area, an interior check and the earlier San Pablo and eastern survey corridors. The survey locations classify outcomes only. Neither the solver nor its coefficients select cells by location.

### Forcing and currents

The archived [input inventory](input.json) contains the original face stress divided by density, in m²/s², at 07:00, 11:00, 15:00 and 19:00. The first three supply the following four hours. The 19:00 stress is used only for checking coverage. We verified the first binary slice directly against the full file. In later snapshots only the four-hour property ranges include all 409,056 bytes of the stress field. The original temperature and salt fields do not enter this calculation except at the start of each simulation.

The file contains no directly supplied vertical diffusivity. We calculated a diagnostic approximation using the [previous local Richardson implementation](../bay_stratification_20261229/diffusion.py). Surface wind is the first issued speed, treated as a 10 m proxy because the archive lacks the reference height. The earlier heat rate remains fixed except in the separate [solar experiment](sun.json), which adds the existing C30 shortwave scenario. True hourly air-water exchange is unknown.

### Vertical exchange

1. Form the mean velocity of each of the four equally thick groups on every original triangle. Interpolate these velocities to each half-hour midpoint. Square the difference between adjacent groups on each face before averaging by pressure area, so separate channel directions cannot cancel. Divide by the squared separation of the two group centers for shear squared.
2. Use the run's starting salinity and temperature to calculate density. Divide positive density increase with depth times gravity by mean density and spacing for the stable buoyancy frequency squared. Divide this by shear squared, with the earlier numerical floor of 1e−14 s⁻², to estimate the gradient Richardson number.
3. Estimate local friction speed by blending the cubes of the surface and bed friction speeds according to interface distance from each boundary, then taking the cube root. The wind-only sensitivity removes the bed term. With water depth H, speed u and reduction factor f = 1/(1 + 5 Ri), use the earlier diffusivity expression K = (H u f²/15 + 0.0001) f + 0.00001, in m²/s.
4. In the exposure treatment, cap the time available for turbulent growth by the surface and bottom turnover times separately. Each is the adjacent group volume divided by half the absolute horizontal net transfer summed over its contacts. Use elapsed time if the flow is zero. For distance d from a boundary and time t, the fraction of the additional diffusivity reached is 1 − exp(−K t/d²). Keep the larger of the two boundary fractions. Preserve the background floor. This local clock depends on the pressure mesh.
5. Each substep carries the new heat increment with donor water at all horizontal and vertical contacts. Heat arriving at the surface enters the upper group first. Solve the three pairwise exchanges implicitly, using the ending water volumes. For each adjacent pair the transfer coefficient is the time step times area times diffusivity divided by group separation. The two layers receive equal and opposite changes. No diffusive heat escapes through the bed. In the uniform control, each group instead receives its own share directly.

This experiment diffuses only the added heat relative to the unheated transport. It leaves the original salinity and advected temperature controls intact. Applying the same diffusion to background gradients, changing buoyancy or revising the pressures would constitute different experiments. The existing pressure-water mismatch remains an explicit exterior term at current local concentration.

### Bottom accounting

In [the report without estimated sunlight](constant.json), the additional bottom constraint is a diagnostic. At the end of each substep, move the entire bottom increment into the group above, preserving its signed amount after accounting for different layer volumes. Record the absolute transfer as well as its sum. A positive signed return moves heat toward the surface. A negative return moves heat downward. We count a transfer as uphill when the warmer group gains heat from the cooler group. A separate check counts transfers that end beyond equal temperature, including those already uphill at the start. Another check uses only the added temperature to assess the direction.

The `energy` tables express accumulated energy divided by mask area and elapsed time in W/m². They separately record horizontal transport, vertical advection, exterior adjustment, direct input, diffusion, artificial return and remaining bottom amount. In a bottom budget, the upward return is subtracted. Inputs for the whole column are reported separately. Gross values sum absolute amounts before cancellation. The two `bottom_*_change` values are in °C against the unheated bottom at each location, independent of the discrepancy from the original forecast. The `mixing` terms give area averages of the interface and interval means, in m²/s for diffusivities, seconds for exposure and m/s for bed friction speed.

## Reproduction

Run the [offline checks](verify.py) from the repository root with standard Python. The preceding heat and depth studies must be present.

```sh
python -IB tools/validation/bay_pressure_diffusion_20261231/verify.py
```

For all numerical runs, use the [same frozen inputs and software](../bay_pressure_march_20261231/REPRODUCE.md) and a separate, empty OUT directory. No new data is fetched. The [fourteen small tests](check_exchange.py) include an independent dense solve, convergence to a matrix exponential, vertical advection in the absence of diffusion, a forced uphill transfer, future-stress rejection and exact heat and water budgets.

```sh
set -eu
v="$PWD/tools/validation"
study="$v/bay_pressure_diffusion_20261231"
survey="$v/bay_strait_20261229/sections.json"
export PYTHONPATH="$study:$v/bay_pressure_penetration_20261231:$v/bay_pressure_heat_20261231:$v/bay_pressure_march_20261231:$v/bay_resolved_corridors_20261231:$v/gate_resolved_faces_20261231:$v/native_coast_mortar_20261231:$v/delta_bay_reference_flux_20261231:$v/delta_bay_linear_depth_20261231:$v/delta_bay_coupling_20261231:$PWD/python:$PWD/tools:${PYTHONPATH:-}"
export OPENBLAS_NUM_THREADS=1 OMP_NUM_THREADS=1 MKL_NUM_THREADS=1
python -BPs "$study/check_exchange.py"
run_case() {
    python -BPs "$study/window.py" "$FIRST" "$DATA" "$GEOMETRY" "$RAW" "$survey" "$@"
}
run_case "$OUT/constant.json"
run_case "$OUT/sun.json" --sun
python -IB "$study/verify.py" "$OUT"
for item in input.json constant.json sun.json
do
    cmp "$OUT/$item" "$study/$item"
done
```

[Notebook entry](../../../docs/lab-notebook/entries/bay-pressure-diffusion-20261231.json)
