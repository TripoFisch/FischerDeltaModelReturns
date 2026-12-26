# Reproducing the sixteenth review

The [previous review](../fifteenth/methods.md) gives the model and data sources for the controls. The new code runs historical experiments. The public forecast service retains its previous model.

## Offline checks

From this directory run `python verify16.py` using Python 3.14 with assertions enabled. This uses the standard library and the archived evidence in the repository. It verifies clocks, observed and modeled peaks, sample masks, volume and salt budgets, eligibility, the development ranking and the final choices. Leave FDMR_RESULTS unset when checking the included evidence. See [the experiments](experiments.json), [input hashes](inputs.json), [screening results](evidence/screen.json), [selection](selection.md) and [all decisions](evidence/decisions.json).

## Numerical reproduction

Build the extension at the repository root with `cargo build -p fdmr-py --release --locked` and make the resulting module importable as fdmr_py. The simulations also use the project Python modules, NumPy, SciPy, tifffile and Node. Extract all archives in the input inventory under one directory. Set FDMR_EVIDENCE_ROOT to the absolute checks-data path. The sixteenth archive adds 38 Dutch files and eight USGS sensor files. The survey and terrain are in the earlier archives. No new downloads are needed to run the manifest with those inputs.

Run `python run_sixteenth.py test` from this directory to check the code and existing evidence. To repeat simulations, point FDMR_RESULTS at an empty absolute directory. Set FDMR_JOBS for concurrency. The supported commands include

```
python run_sixteenth.py preferred rotterdam pia
python run_sixteenth.py preferred benicia flood
python run_sixteenth.py
```

The full run recreates the comparisons. Use the same compiler and module versions for bitwise control checks. The native math tests run with `cargo test -p fdmr-math --release --features layered --lib --locked`. We also repeated both principal methods and controls for every period in a separate output directory. All 54 Rotterdam and 38 Benicia results matched.

## Rotterdam

The original profile and peak finder remain intact. A ten-day window includes two days of spin. We use the previously tested four-tide mean of deep marine chloride at Hoek van Holland to represent freshwater discharge conditions. Let F be one minus the smoothstep from 17 to 20 PSU equivalent, using chloride divided by 554, and P the spin value of F. The last trial used length L = 440 − 385 min(F, P) + 2,200 max(P − F, 0) in metres. This controls longitudinal dispersion. The same vertical exchange rule multiplies mixing time by 1 + max(L − 440, 0) / 2,200.

In [the ebb trial](residual.py), compute the sea level change over the past hour. Subtract half of max(L − 440, 0) multiplied by the fall divided by 0.35 m, limited to the range zero to one. Use this new length in both exchange terms. Rising water and lengths at or below 440 m are unchanged by this step. The scale and slope are model hypotheses. The calculation never reads the observed Lekhaven crest. [Path samples](path16.py) cover 18 channel sections. [Column samples](profile_nl.py) store both layer boundaries, bed and water level, all three layer means and the actual seven-metre sample. The latter must match the scored series exactly.

The [thin-layer test](thin16.py) is a separate development experiment. The usual sequential two-layer transfers limit the amount of salt that crosses a very thin middle layer in one step. We used the existing 0.1 m depth floor as a trigger to evaluate positive-area thin columns with a simultaneous implicit solve. For a pair of adjacent layers use conductance equal to diffusivity divided by centre separation times the sum of reciprocal true depths and the reduced area A₁A₂/(A₁+A₂). Eliminate the two outside concentrations and solve the common middle concentration from the salt balance. The updated concentrations stay between the initial extremes. The largest relative salt residual was below 4 × 10⁻¹⁶. A synthetic column test takes the middle depth down to 10⁻⁸ m. The field calculation refuses either independent period.

## Benicia

[NOAA topobathymetry](https://chs.coast.noaa.gov/htdata/raster2/elevation/NCEI_ninth_Topobathy_2014_8483/CA/index.html) provides the [previous cross sections](../fifteenth/openings.py). For the main comparison we retain the minimum connected width at each elevation on the six surveyed crossings. The eastern sill is face 24, east of cell 23 at the bridge. The water volume flowing west through each of its upper layers over a step limits the volume exchanged with the deeper pocket. We further bound that volume by the available shear energy per unit mass, half the squared speed difference, divided by the buoyancy cost g × 0.00076 × positive salinity contrast × layer centre separation. The active fraction never exceeds one. These are modeled flows and a sensitivity assumption about their ability to mix.

[The exchange](exchange16.py) divides the volume by the 2,000 m cell length. For section areas A and B, let r be 1/A + 1/B. Exchange (S₂ − S₁) × (1 − exp(−r V)) / r between the two salt inventories for exchanged cross section V. This conserves salt and does not alter either layer area. We check each update, including the null test against the previous crossing-only run. The primary variant uses the full permitted amount. Other tests change the fraction, layer, direction or span of the survey restrictions. Every run uses the same observation depths and 14 scored days after four days of spin. The two flow classes are fixed by the reference clock.

## Keansburg

The [offshore trial](shelf16.py) integrates the along-edge pressure acceleration and wind stress divided by water density and depth along the two connected edges of the parent grid. The input wind stresses are already divided by density. The water depth is bounded below by one metre. We divide the integral by gravity and relax the gradient over the long-wave crossing time computed from segment lengths and depths. The inverse Sandy Hook reconstruction sets the common level as in the earlier controls. Only Sandy has the pressure plane. Separate tests isolate pressure, wind and an instantaneous balance. The [nested shoreline](nest16.py) uses the same local waves, terrain, grid, probe locations and boundary interpolation as the shoreline controls. No Keansburg data set any boundary.

The [record reader](records16.py) checks the USGS site, GMT clock, NAVD 88 datum, sampling interval, instrument elevation limit and recorded crest. Sources are the [USGS Flood Event Viewer](https://apps.usgs.gov/fev/data-download-portal) and the [Sandy archive](https://pubs.usgs.gov/of/2013/1043/). Direct station URLs are stored in [records.json](evidence/records.json). For each six-minute point use the 13 half-minute readings from three minutes before through three minutes after. Reject a point if any value is missing or below the sensor limit. Nearby intervals share the endpoint. Convert feet to metres with 0.3048. Preserve the 0.01 ft difference between one published crest and the source file. The two offshore wave records have two-second spacing. They are excluded from storm-tide scores.

[Extra probes](gauges16.py) sample the original and trial simulations. All other outputs must match the runs without the extra probes. The finer outer grid covers six stations, the coarser five. The Gowanus Canal comparison is available only on the finer grid. We report separate raw maxima and sustained readings. For sustained timing we require a half hour of valid samples on either side of the observed maximum. The seven valid points at MID-001 cannot establish a sustained crest. These stations provide additional checks and do not replace missing samples in the main gauges. A difference of peaks describes separate maxima, which can occur at different times.
