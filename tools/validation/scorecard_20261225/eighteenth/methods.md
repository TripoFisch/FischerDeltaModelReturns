# Reproducing the eighteenth review

See the [previous methods](../seventeenth/methods.md) for the native build, gauge sources, input conventions and earlier controls. Run `python verify18.py` in this directory with assertions enabled and FDMR_RESULTS unset. This uses the standard library and checks the archived results. The forecast release is separate. Both preferred salt replays use the earlier accepted methods.

For simulations, build `cargo build -p fdmr-py --release --locked` at the repository root. Make the extension available with NumPy, SciPy, rasterio and the project dependencies. Install Node for the local storm solver. Extract the archives listed in [inputs.json](inputs.json) to a common location. The new archive contains 260 Dutch records including screening inputs. Set FDMR_EVIDENCE_ROOT to the absolute path of the resulting checks-data directory. Run the tests against the archived evidence. Then set FDMR_RESULTS to a fresh absolute directory for new runs. FDMR_JOBS controls concurrency. Exact numerical comparisons can depend on compiler and Python versions. We used Python 3.14.

```
python run_eighteenth.py test
python run_eighteenth.py preferred rotterdam feb22nl
python run_eighteenth.py preferred benicia flood
python run_eighteenth.py
```

The full command runs the [manifest](experiments.json) and repeats the coverage screen offline. The original data retrieval used `python screen18.py download` with the archived development results present. The [selection record](selection.md) distinguishes independent tests from repeated computations. In a separate directory we regenerated 31 water columns, 62 Rotterdam results and 38 Benicia results. All 131 matched the original JSON values. The two preferred example commands also matched.

## Fixed sensor depths

[The baseline](baseline18.py) uses fill-200 with unchanged transport, forcing, section widths and fixed sensor elevations −2.5, −5 and −7 m. It saves the four layer surfaces and three concentrations for every sample. Convert salinity to chloride with the existing factor of 554 mg/L per unit. The original piecewise linear reconstruction conserves salt per layer but its one-sided estimates can differ.

[The reconstruction](layer18.py) uses cumulative cross-sectional area, integrating piecewise linear width analytically. At an interface let J be the positive jump from the upper side to the lower side. Let U and B be the areas above and below over which to join the profiles. Each is at most half its layer area and at most interface width times 8 m. These bands need not have equal areas. Use the same returning-plume condition as the preceding review, an adjusted mixing length above 440 m. Require increasing layer means across this boundary, a positive jump, and all layers thicker than 1 mm.

Add J B/(U+B) above the boundary and subtract J U/(U+B) below it, tapering linearly to zero at the outer edge of each band. Each lobe integrates to J U B / (2 (U+B)) in absolute value. Their signed sum vanishes and the two limits at the interface coincide. This changes the inferred reading only. No transport or layer inventory is updated. The width limit is experimental. The checks cover unequal areas, collapsed bands, zero intervention, bounds at the three depths, inherited water and salt residuals, and identical measurement masks. Recompute maxima and peak times inside the original tide windows.

## Salt removal at Benicia

[The trial](exchange18.py) combines the earlier western opening limited below −11 m and the existing energy-limited exchange over both approaches with a flow-dependent test of horizontal spreading. At each 15-minute sample sum the three signed layer discharges at faces 23 and 24. Also sum just the two deep discharges. Use zero added dispersion length for the following interval when total flow is seaward and deep flow is inland. Otherwise retain 320 m. The setting applies to the whole layered block. It can affect upstream and surface results as well as the bridge. Signed advection remains active. The flood experiment used zero added spreading in 704 of 1,728 intervals sampled for this rule.

The alternative vertical paths limit exchange to the middle layer, route a surface contribution to that layer or split the exchange volume between the two interfaces. Equal and opposite exchanges conserve salt. The fixed 320 m control reproduces all 19 prior results. The last five days overlap the flood record. The 171 ebb and 309 flood samples use the inherited velocity clock across trials. Daily RMSE and mean bias are separate calculations. The post-peak comparison includes the observed 15:00 maximum and the following 35 readings. The model never uses observed concentration to decide when to switch.

## Shoreline wave forcing

Use the original four directional parents and the fourteenth review's controls. Keep all incident fluxes, boundary interpolation, gauge coordinates, step sizes, volume accounting and masks unchanged. [The shoreline calculation](nearshore18.mjs) recomputes depth only for the wave solver every six minutes. For a cell with elevations z and water level η, the depth-limited wave energy scales with the mean of max(η − z, 0)² over all subcells. Use its square root as the effective depth. [Depth moments](surf18.mjs) are computed from sorted elevations and cumulative sums. This is an approximation for mixed land and water. Variants test depth over wet area alone and depth-dependent resistance.

The optional [split wave experiment](../eleventh/radiation.mjs) lets the local wind component take the unused part of the squared breaking-height limit after the incoming component. Add directional stresses separately. Only the remaining local component propagates along its own ray. This assumes distinct sea states and may overstate energy where the incoming waves already include the local wind sea. Previous runs retain the larger component by default.

The [paired evaluation](compare18.py) keeps the first 240 spin-up intervals out of the scores. Relative volume error was below 2 × 10⁻¹⁵ on the nine primary grids. The maximum Courant number was below 0.683. All nine gate probes stayed wet and no flow was lost or limited. The independent crest and the peak order are separate from RMSE on the digital record.
