# Could rain or changing river head explain the late-March New Hope water loss?

[Sturgeon lab notebook](https://tripofisch.com/sturgeon/lab-notebook/delta-flood-scenes-20261230.html) · Bay-Delta water pathways · 2026-12-30 · completed

Observed rain explained only a small share of the March acceleration at New Hope. A pressure-dependent pump calculation cut 6 April errors from 413 to 114–123 but worsened the next result. Thermal infrared also challenges the apparent temporary drying on 30 March.

## Question

How much of the apparent acceleration and brief refill can independently measured rain and nearby river levels support?

## Method

Select the nearest public precipitation records by location and 1986 coverage. Retain quality flags. Compare rain volume over the active ground to the acceleration in net water loss inferred from the broad images. Carry prior removal and independent precipitation through the same terrain storage without applying a second loss.

Compare matched March wet-dry-wet reversals against the minimum refill implied by the broad April equivalent surface. Test how an ideal one-way pressure release responds to observed external stages. Keep the level proxy, assumed geometry and observed future weather separate from forecasts.

Compare separately measured thermal radiance with the two reflective interpretations on opposite tiles. Preserve the temperature quality veto. Use Daymet as a geographic check on gauge rain.

Test all nonincreasing responses to lift through threshold mixtures with missing-hour bounds. Then estimate a single prior response parameter for a capped constant-power or quadratic curve and propagate storage using measured later outside levels and rain. No subsequent interior stage is supplied.

## Measured

Report coverage, conflicts, units, predicted wet area, volume limits, hourly support, sign and sensitivity. Preserve past observations, hypotheses and negative results.

## Results

Only one of five nearby gauges had a complete unflagged daily precipitation record. Adding rain to the previous net loss left an inferred increase of 5.17–7.79 m³/s between the first two intervals. Daymet at the survey point left 5.34–7.96 m³/s. Later observed rain improved both primary comparisons, but shifting daily totals one day forward reversed that gain.

Under the broad April surface, the 260 QA_PIXEL temporary reversals would require at least 504,595–510,484 m³ restored locally, or 195–197 mm of direct rain on those cells alone. Sacramento Airport recorded 8.1 mm and Daymet estimated 15.47 mm. Collection from the whole ground, internal redistribution, external inflow and prior stage remain uncertain.

Thermal radiance sided with the two wetter optical results on 386 of 396 disputed cells, and 202 of 206 with extra cloud clearance. The temperature quality scale spanned the decision boundary at all 396. No cell passed the strict joint quality screen. All wavelengths came from the same overpass.

The interpolated water surface never exceeded the nearby Benson Ferry stage during 846 measured hours. The minimum capacity consistent with fixed decreasing discharge at greater lift varied from 12.30 to 31.91 m³/s on the two majority-image halves with rain. Missing hours and interior stage assumptions changed these bounds substantially.

The quadratic pump response with observed external rain and river levels reduced 6 April errors to 114–123 from 413. It increased 22 April errors to 160–253 from 153, with 74 river hours missing. The constant power alternative also regressed. All 144 forward water budgets closed within 0.000002 m³.

## Physics

A fall in external water level could allow faster removal for the same machinery, but the response was not consistent across both intervals. The additional thermal evidence reinforces the case for caution with a single water flag.

## Prediction

Conditional hydraulic replay with retrospective external inputs only. No operational or forecast score changed.

## Decision

Keep all original observations and withhold the pressure response. Seek paired stages and dated operations at the actual outlets. Do not turn the inferred effective withdrawal or camera result into a model setting.

## Limitations

The single complete rain gauge was 30.7 km away. Daymet is an estimate that may use overlapping observations. The gauge is not a measurement at the outlet. The contact points, pump curves, operating dates and actual levels are unknown.

The detector footprint spans several delivered pixels. Thermally similar ground does not prove inundation. The partial date supplied no stage estimate. The physical water calculation is conditional on the later equivalent stage.

The external rainfall and river gauge samples were obtained after the issue. This previously studied flood cannot establish independent forecast performance.

## Reproduction

Follow README.md in tools/validation/delta_flood_scenes_20261230. After the public acquisition steps, run forcing.py, thermal.py, lift.py, pressure.py and verify.py offline with the previous event and optical caches. Repeated runs matched the saved numerical outputs.

## Record history

- 2026-12-30 · Registered independent rain and pressure checks before downloading the 1986 precipitation records or computing the new diagnostics. The previous optical disagreement and net-loss estimates are already known.
- 2026-12-30 · Registered long-wave radiance and temperature checks before accessing thermal windows. Earlier reflectance results are already known.
- 2026-12-30 · Registered an inverse test of fixed discharge versus lift after the rainfall and gravity screens. No receiver or operating policy is assigned to the model.
- 2026-12-30 · Registered two specific pressure-response laws with a prior-only fit after the fixed response bound proved sensitive to missing observations. Future external rainfall and BEN are retrospective forcing.
- 2026-12-30 · Registered a gridded weather check at the site to examine sensitivity to using the one complete but distant rain gauge.
- 2026-12-30 · Completed the forcing, pressure, thermal and point checks. Repeated offline with frozen source inputs and verified 144 water ledgers and five synthetic inverse cases. All previous scores and operational parameters were preserved.

[Evidence and original files](https://tripofisch.com/sturgeon/lab-notebook/delta-flood-scenes-20261230.html#evidence) · [Record](https://tripofisch.com/sturgeon/lab-notebook/records/delta-flood-scenes-20261230.json)
