# Reproducing the fourteenth review

Start with f49ca6b9f3afe8241dbb96654c1d3b8ed33dd8a2 for the [control definitions](../thirteenth/methods.md). This directory holds the historical experiments, their raw numerical outputs and score checks. No live forcing, forecast calibration, map, station datum or time correction is deployed by this experiment.

## Execution

Use Python 3.14 from this directory. `python verify14.py` checks the recorded decisions with the standard library. It reads earlier reviews in the same repository. The artifact includes earlier score files and the paired traces for all complete comparisons. No fetch is needed for score verification.

Numerical reruns use Node, NumPy, SciPy, tifffile, the project Python modules and the archived sources in [inputs.json](inputs.json). Build the Python module at this revision with `cargo build -p fdmr-py --release --locked`. Make the resulting extension importable as fdmr_py. Extract the archives together and point FDMR_EVIDENCE_ROOT to the resulting checks-data directory. For new runs set FDMR_RESULTS to an empty absolute directory. Use FDMR_JOBS to bound concurrent processes. Run the tests against the existing archive or the complete new output.

```
python verify14.py
python run_fourteenth.py test
python run_fourteenth.py preferred rotterdam pia
python run_fourteenth.py preferred benicia flood
python run_fourteenth.py
```

The final command runs the [full manifest](experiments.json) and recomputes the decisions. The two preferred commands retain the previous controls. Test the native sill path from the repository root with `cargo test -p fdmr-math --features layered --lib`. Its test checks both pressure directions, closed and open deep flow, invalid elevations and conservation. Passing the empty list clears the optional crests. The earlier solver path remains the default.

## Rotterdam

We preserve the Hartel loop, barrier aperture schedule, upstream and side forcing, layer model and 330 m lower-layer slack exchange. The control selects 55 m or 440 m once at the start. The principal trial uses the preceding 298 ten-minute boundary samples, about four semidiurnal tides. During spin-up the initial estimate uses the first 288 samples, ending before the first scored reading. Thereafter the calculation uses the available trailing samples of the original gap-checked forcing. No scored chloride measurement enters the calculation. We use the previous conversion of 554 mg/L chloride per PSU equivalent.

For mean deep salinity S at Hoek van Holland, clamp (S − 17) / 3 between zero and one to obtain x. The length in metres is 55 + 385 x² (3 − 2x). This uses a continuous slope at both ends. The bounds and adjustment time are trial assumptions. The normal and strong-flow lengths match the previous two limits. The smooth change uses the existing native dispersion setter. We checked other averaging horizons, salinity depths, delayed salt recovery, head dependence and increased or decreased turbulent exchange during a transition. The exposure file reports the whole forcing including the last endpoint. Each integration uses 1,440 steps.

All 19 earlier windows and the four supplemental windows enter the pool. The first score in each triplet is the original result for the first 19 and the pre-promotion control for the four supplemental winters. Only the 19 count toward the 76 original comparisons. The second and third scores are the starting and trial replays. The pooled error uses all paired samples, with one contribution per reading. Peak errors use the first maximum in each fixed tidal interval. We count 237 earlier tides and 50 supplemental tides. The five tides after reopening are already in the 237. A separate sensitivity cannot qualify on its February result alone.

## Benicia

[NOAA’s 2022 CUDEM tile](https://noaa-nos-coastal-lidar-pds.s3.amazonaws.com/dem/NCEI_ninth_Topobathy_2014_8483/CA/ncei19_n38x25_w122x25_2022v1.tif) provides NAVD88 elevations on the one-ninth arc-second grid. The numerical input is a small [survey extract](inputs.json). To regenerate it install Rasterio and run `python survey.py PATH_TO_TILE`. The script verifies the full tile digest. It samples transects every 100 m from −8,950 to +4,950 m along the previous alignment with the bridge at zero. Each transect is 2.4 km wide with 5 m samples, normal to the mean direction over two kilometres. Keep the connected channel and subtract the earlier 0.969 m offset. This grid is a composite terrain model, with no guarantee that it resolves all dredging or represents the 2024 bed.

For each face from 20 through 25 take the shallowest of the deepest elevations in the 20 intervening cuts. The optional face crest can only raise the previously inferred aperture floor. Pressure and accepted water transport use the same floor. Tracers follow accepted transfers. Bed pockets retain storage. Face 24 east of the bridge has a −12.65 m high point between the deeper cell centres. The trial represents a crest across the section without resolving lateral bypass. Variants also tested spatial smoothing, use at fewer faces, averaged channel sections, constrictions and combinations. None move the bridge sensors or alter their sampling rule.

The tests reuse 19 windows of 18 days including four days of spin-up. The 480-sample flood subset and its 171 ebb and 309 flood samples use the fixed control classification. They do not add weight to the 19-period pool. Deep-current signs at face 23 are modeled diagnostics. The observation is specific conductance in µS/cm.

## Keansburg

We reran four directional-wave parents. Before combining the two directions, we sample the energy flux proportional to significant height squared times group speed for each direction and the shared wind sea. We store the flux in millionths and map it to the local grid perimeter with bilinear weights. Only the incoming edges supply flux. The nested solver propagates it using local water depths, stops transport at dry ridges, limits significant height to 0.60 times water depth and adds the divergence of wave radiation stress to the momentum balance. Sensitivities use 0.45 and 0.78. We apply no additive wave height correction to the parent water level. The parent already includes offshore wave effects. The two-ray approximation and one-way coupling omit a full directional spectrum, local feedback and individual wave runup.

The quiet comparison keeps those same parent elevations and turns off only local wave stresses. All four parents and all nine quiet simulations matched the previous archive. The volume and Courant checks apply to each solve. The controls use the same pairs as the trial, including both shoreline probes. The observed Sandy peak is separate from the time series with missing observations. Smaller storms use the same recorded rise, crest and recession checks as before. We tested all nine combinations plus the two breaking sensitivities. The maximum relative nested volume error was below 1.3 × 10⁻¹⁵ on the nine primary runs. The maximum Courant number was below 0.69.
