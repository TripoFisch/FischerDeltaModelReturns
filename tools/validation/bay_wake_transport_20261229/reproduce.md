# Momentum transport around an island and forecasting the split between layers

The island comparison asks how two parts of the water column move **given their measured mean**. The field tests estimate both parts and their mean up to fourteen days ahead using only earlier currents and a deterministic tide clock. The flume errors cannot be compared directly to forecast errors. These are research calculations outside the operating solver.

## Reproduction

Follow the [earlier input and environment instructions](../bay_current_transfer_20261229/reproduce.md) through the original NOAA, USGS and Run24 checks, including the original exclusion dates. Set RESEARCH to the scratch root, ST to the earlier field study, and use build/current-transfer as the earlier working directory. Copy the current scripts, the C++ source, the expected Run21 receipt and comparisons.sha256 into build/wake-transport. Keep the original tables separate. Copy [sky.py](../bay_forecast_layers_20261229/sky.py) to build/forecast-layers/out. Run from build/wake-transport with a C++17 compiler, Python 3.11 or later and the same earlier dependencies.

```sh
export OPENBLAS_NUM_THREADS=1 OMP_NUM_THREADS=1
export PYTHONPATH="$RESEARCH/build/current-transfer:$ST/out:$RESEARCH/build/cadence:$RESEARCH/build/projections:$PYTHONPATH"
g++ -std=c++17 -O3 -Wall -Wextra -shared -fPIC -x c++ transport.cpp.txt -o coupled.so
python -B get_second.py
python -B flow.py check
python -B edge_check.py
for r in 24 21
do
  for n in 4 8
  do
    python -B flow.py "$r" "$n"
    python -B flow.py "$r" "$n" vertical
  done
done
python -B assemble.py
python -B impedance.py
sed -n '1,/^def project(/p' ../forecast-layers/out/sky.py | sed '/^from engine import /d; /^def project(/d' > astronomy.py
python -B orbit.py
python -B friction.py noaa
python -B friction.py usgs
sha256sum -c comparisons.sha256
```

The astronomy command extracts only the orbital functions and their numerical imports from the study run in parallel. No earlier profile data or predictions are read from that study. Floating point, compiler and library differences can affect exact hashes, so also compare unrounded tolerances and numerical decisions. Use a private scratch directory for generated arrays and binaries.

## Island tests

Paul M. Branson (2025), [Laboratory 3D Velocity Fields of Shallow Island Wakes in Oscillatory Flow](https://doi.org/10.26182/wzfp-n564), University of Western Australia. The [repository](https://research-repository.uwa.edu.au/en/datasets/laboratory-3d-velocity-fields-of-shallow-island-wakes-in-oscillat/) lists CC BY-SA. The island tables derived from these measurements are shared under the same CC BY-SA terms. Changes consist of masking, selecting frames, bin averaging, numerical simulation and scoring. The original files are excluded. The earlier receipt pins Run24. [This archive receipt](run21-source.json) pins the second processing variant. Only its directory and the chosen 242 MB member are requested from the much larger archive.

* The original Run21 trial failed its regular-clock requirement. The replacement discards everything before 42 s and retains the original verification start at 344 s. Run24 verification starts at 342 s. Both have 12 equally spaced measurements from 3 to 19.5 mm above the bottom in a 23 mm water column. Use complete columns through time. Compare the mean of the bottom six samples minus the 12-sample mean for the streamwise component. The upper departure is its negative. A weight of at least 0.9 defines a separate image sensitivity. It is no guarantee of accuracy.
* The implicit 24-volume diffusion solve imposes a common pressure acceleration at each substep to reproduce the measured mean at the sampled elevations. Both horizontal components are advanced. The fixed calculation must reproduce the earlier diffusion model. A paired-face donor step carries the momentum at the mean speed, at each layer speed, or using the linearized interaction with the gradient of the mean. A receiver can take at most 80% of a cell in each internal step. This bound does not constrain the pressure source or the linearized interaction.
* For the two return-flow alternatives the layer divergence has its column average subtracted and is integrated upward from zero flux at the bed. For the revised vertical calculation a missing neighbor contributes zero to the gradient. Horizontal transport never crosses an unobserved face. The original failed wall condition is replayed only on a spatially uniform test in edge_check.py. The new alternatives stop above ten times the imposed speed scale. The original unstable results remain in the comparison.
* In ledger.csv, steps counts nominal substeps and inner counts actual donor steps. Horizontal error checks the integrated advective change against face contributions including divergence and linear forcing, normalized by cell count. Vertical error compares the implied increment with the pressure and bed terms. Mean error checks the sampled constraint. The ledger accumulates norms of the changes due to divergence and any linear source, pressure and bed traction in m/s. Peak is the largest absolute component. The top residual and maximum absolute column divergence for return flow are rates in inverse seconds. A zero outside the return methods means the term was unused. Balance accounting here does not prove continuity of the observed mean or conservation of salt in the Bay.
* Scores use m/s. A correctly signed hit requires opposite directions separated from zero on both sides by at least the selected fraction of the reference speed. False calls include reversed orientation. The main cutoff is 0.05. Turns use the same matching and quarter-cycle penalty as the earlier tank study, in seconds. Refinement compares lower departures over all evaluation points with four and eight steps. Neighboring pixels and successive frames are correlated.

## Field comparisons

The same [NOAA historical observations](../bay_current_transfer_20261229/receipts.json), depth masks and six-minute clock as in the earlier work supply 14 primary profiles. Four were used for earlier development and ten were added later. Names of these cohorts refer to study order. NOAA supplied the measurements and did not produce these forecasts. The USGS comparison uses the earlier [seasonal windows](../bay_tide_prediction_20261229/reproduce.md) and keeps earlier held-out months closed. Use all the earlier valid timestamps and the same matched holding control. No operational availability of archived observations at these issue times is established.

* In impedance.py the fitted mean amplitudes force the analytical harmonic response of a vertical diffusion column. The surface is stress free. At the bed the alternative linearizes drag about the prior RMS speed. Divide the result at sampled heights by its sampled mean before forming the lower half. Each of seven viscosity choices and the additive residual use prior measurements only. An unrestricted residual in the same linear space algebraically restores the earlier harmonic shear fit.
* Orbit uses the low-precision orbital elements and leading perturbations described by [Paul Schlyter](https://stjarnhimlen.se/comp/ppcomp.html). Separate lunar and solar daily and twice-daily bands can have distinct delays. Products represent higher frequencies. The local variant uses the delays fitted to the earlier mean before forming products and signed quadratic speed terms. The coefficients are fitted responses, not a measured bed drag law. The layer exchange tests preserve each specified forecast mean. These studies use no site-specific constants or knowledge of future observed velocities.
* Friction compares this clock with seven fixed frequencies with the same class of quadratic predictors. The latter include a fixed first overtide. A further pair of regressions increase weight around the first fit’s slack water. All scales come from the training period.
* Scores are in m/s and minutes. False alarms concern presence of opposing directions at 2 cm/s in each layer. Signed hits additionally require correct orientation. A missed measured turn costs 90 minutes. Summaries weight stations or seasonal issues equally. Wins and losses above 5% are against the seven-frequency reference called lunar. Week and final-day values require 80% support. Where the seasonal baseline is missing, compare holding only on matched issues. The earlier and newer NOAA estimates rely on several common dates. Month resampling of the USGS errors is exploratory.
