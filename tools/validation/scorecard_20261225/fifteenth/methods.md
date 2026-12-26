# Reproducing the fifteenth review

The [previous review](../fourteenth/methods.md) describes the control simulations at 014688580a4ff37510ad114d0737b552bbe617ec. The new code runs historical experiments. Forecast production and observation processing retain their previous settings.

## Reproduction

Run `python verify15.py` in this directory with Python 3.14 and assertions enabled. The offline check reads the archived observations, traces, decisions and earlier reviews using the standard library. It recomputes the peak comparisons, coverage, budgets, ordered choice and promotion decisions. See [experiments.json](experiments.json) for every pilot and full run, [inputs.json](inputs.json) for the archive hashes, [screening results](evidence/screen.json) for coverage and [selection notes](selection.md) for the independent comparison.

For numerical reproduction, build the native module from this revision with `cargo build -p fdmr-py --release --locked`. Make the resulting module importable as fdmr_py. The runner uses the project Python modules, NumPy, SciPy, tifffile and Node. Extract the input archives into the same directory. Set FDMR_EVIDENCE_ROOT to the resulting absolute checks-data path. Use the previous survey extract in fourteenth/sill.npz and terrain in thirteenth/keansburg.npz. The fifteenth archive includes the two incomplete screening windows as well as the complete new windows.

```
python run_fifteenth.py test
python run_fifteenth.py preferred rotterdam pia
python run_fifteenth.py preferred benicia flood
python run_fifteenth.py
```

For simulations set FDMR_RESULTS to a separate, empty absolute directory. Use FDMR_JOBS to set concurrency. The last command runs the full manifest, computes the paired metrics and verifies the decisions. Leave FDMR_RESULTS unset to check the archive. Use `cargo test -p fdmr-math --release --features layered --lib --locked` at the repository root to exercise both signs of the pressure gradient, full and zero openings, invalid geometry and conservation.

## Rotterdam

[Returning salt](returning.py) uses the two-day spin and the latest four semidiurnal tides of deep chloride at Hoek van Holland. The freshwater fraction is one minus a smoothstep between 17 and 20 PSU equivalent, with chloride divided by 554 as in earlier tests. The four-tide mean is initialized from the first 288 ten-minute samples. Only the first 288 steps use this initialization. Scored steps use the trailing average.

Let F be that fraction and P its initial value. The baseline mixing length in metres is 440 − 385 × min(F, P). The trial adds 2,200 × max(P − F, 0) to represent increased along-channel exchange as marine water returns. Vertical turbulent exchange is multiplied by 1 + max(0, L − 440) / 2,200 where L is the resulting length. This length is a parameter in the exchange flux proportional to the absolute modeled flow. It is neither a measured excursion nor a displacement applied to particles. The two changes are experimental parameterizations. The large maximum length of 2,640 m warrants caution. No value uses the date, scoring station or observed peak.

We tested smaller and larger lengths, flood and ebb weighting, relaxation and multiple turbulent exchange strengths. The winning development trial changed just two of 23 periods. The three full trials each preserved the 76 comparisons against the original on the first 19 periods. Selection used pooled deep error first. The locked comparison covers 315 complete tides. [Path records](path15.py) include 18 sections at ten-minute intervals. Deep layer averages in these files differ from the interpolated measurement at −7 m.

## Benicia

We retained the [previous survey](../fourteenth/survey.py) from NOAA’s one-ninth arc-second terrain model, the previous datum conversion and both bridge sampling depths. At each of six crossings use 20 cross sections spaced 100 m apart. Count connected five-metre strips below each elevation in quarter-metre steps. The primary sensitivity uses the narrowest wet width at each elevation. This lower envelope can combine restrictions from different sections. It bounds conveyance and need not represent any single cut. Other experiments use the harmonic or arithmetic mean width, the central pair of cuts, the shallowest channel, the smallest total area and subsets of the crossings. The single-crossing tests hold the other five crest elevations fixed.

The optional native `set_face_opening` curve supplies the maximum area between the local layer top and the higher of the layer base, adjacent beds and crest. Integrating the width over that interval limits both pressure-driven conveyance and accepted transport. Salt follows the accepted transfers. The curve never enlarges the adjacent areas or remaps stored water. Passing two empty lists clears a curve. The original thin-layer tolerance applies when the curve is absent. A fully open test at all six crossings must match the unchanged flood replay.

The comparison uses 19 periods of 18 days including four days of spin. The final five days in February 2024 include 171 ebb and 309 flood readings under the fixed reference classification. This overlapping subset carries no additional weight. Conductivity is observed. Signed layer flows and velocities are model diagnostics.

## Keansburg

The four directional-wave parent controls are unchanged. An instrumented rerun saves the nine parent probe histories and snapshots of permanently wet cells around each nested shoreline grid. It must reproduce the four original gauge probes at every time step. In [the nested trial](nest15.py) we admit the modeled side stages along each open-water flank, stopping at the first dry bank, shallow edge or incomplete parent stencil. The original offshore transect stays fixed. The interpolated levels replace the closed lateral condition. We apply the same atmospheric pressure gradient as the Sandy parent across the smaller domain. We never add the full inverse barometer height to the boundary. The smaller storms have no corresponding pressure-plane reconstruction. We retain the incoming parent wave-energy flux, two wave directions, local wind and breaking rule from the previous review.

The [New Jersey Department of Environmental Protection](https://dep.nj.gov/wlm/drec/ce/oandm/) documents the 30-foot gate. The [inlet study](https://www.mdpi.com/2077-1312/8/11/865) describes intermittent closures, a current threshold near 0.8 m NAVD and roughly 12 minutes of travel. We used that guideline as a scenario. At the shared face immediately east of the [downstream station](https://pubs.usgs.gov/wdr/WDR-NJ-03-1/pdf/WDR03.Vol1.pdf#page=199), the model blocks or exposes about 9.14 m of the lowest opening in two six-minute increments. Only the modeled seaward stage drives it. The reopening rule mirrors the closing rule. Wave shadows update with the face. Nearby overtopping and other flow paths remain possible.

Fixed open and shut cases bracket operation of this aperture only. We have no exact Sandy operating sequence, surveyed gate alignment within this mesh or pump history. A single partly blocked face at 41–82 m spacing cannot resolve all channel walls or backwater effects. The trial is a sensitivity test at the downstream gauge. It cannot establish how the gate affected flooding inland.

The [USGS peak](https://pubs.usgs.gov/of/2013/1043/pdf/ofr2013-1043.pdf#page=24) is checked separately from the incomplete series. The [published plot](https://pubs.usgs.gov/sir/2016/5085/sir20165085.pdf#page=43) is excluded from every score. The difference of station maxima is distinct from a simultaneous spatial gradient. The time series have only one common usable timestamp under the original masks.
