# Replaying the stratification experiments

All work used revision `419b6536f7ec3e92729cb34c844d877c11405913` on 29 December 2026. The cases are development replays using measured mean velocity and real gradients. No forecast availability or release decision follows. Run `python -B quickcheck.py` here for a standard-library audit of the included summaries and 84 hash references. Keep the original files with LF endings. The first column script stopped before calculation when imports were reordered. The replacement moves the dependent import inside the scorer. The first final control passed an extra timestep argument to the fixed-step wrapper. Its replacement corrects that argument. Keep both failed sources and seals. Run only the corrected files below.

## Full offline replay

Create a fresh private directory with `input/dem.zip` and `build/stratification/out`. Use the [source list](inputs.json) and [previous study guide](../bay_bed_density_20261229/reproduce.md). Under build place the earlier `bed-observed/raw/observed.zip`, `bed-density/raw` USGS 00095 files and `motion` CDEC responses and receipts exactly as documented. Use only the listed open months. The previous programs are imported read-only from the pinned repository. The profile archive, gauge metadata and CDEC rights and attribution are detailed in the [prior input index](../bay_bed_density_20261229/inputs.json). All observations remain private. The previous reader checks the original hashes and decodes only permitted velocity rows. No network steps in this study.

Set RESEARCH to the absolute private directory, VAL to the absolute repository tools/validation folder and ST to the private build/stratification. Copy the study into the fresh out folder, preserving the original reports separately. Work inside that copy with Python 3.13.5, NumPy 2.5.5, rasterio 1.5.2, pyproj 3.8.0 and g++ 14.2.0. Do not run over the original evidence.

```sh
export OPENBLAS_NUM_THREADS=1 OMP_NUM_THREADS=1 PYTHONDONTWRITEBYTECODE=1
for name in stack faces feedback supply
do
  g++ -std=c++17 -O2 -Wall -Wextra -Werror -fPIC -shared -x c++ "$name.cpp.txt" -o "$ST/$name.so"
done
for name in section column_run depth front diffusion profile renewal hybrid feedback independence supply retest
do
  python "$name.py"
done
```

The sealed source files have matching hash lists. Run the compact checks on the originals if a fresh numerical replay has different floating point roundoff. Exact prior input hashes are recorded in [section.json](section.json). Pressure comes from the profiler, the [DWR 10 m elevation model](https://data.cnra.ca.gov/dataset/f902e012-7d8d-429c-8a1a-2bf5b4312532/resource/d10040a8-4880-4f0e-90e7-86f57556bd9d/download/dem_delta_10m_20250312.zip) provides separate retrospective context. Depth quantiles are min, 5%, median, 95%, max. Bed slices are at 50 m steps, −1,000 to +1,000 m, positive toward the right looking downstream. Full widths are unavailable where truncated.

## How the calculation works

Keep the fixed bins, absolute clocks, matched gaps, sign detector and mean of [the density study](../bay_bed_density_20261229/README.md). Only the first 28 UTC days of August 2021 and January and August 2022 are admitted. Two prior days of EC support the original trailing means. A gap resets velocity anomaly and vertical salt to zero. Eligible cases require at least 1,076 of 1,344 readings per fortnight. Time is continuous between halves. Current RMS measures departures from the observed sampled mean. Opposing flow requires the two halves to reach ±0.02 m/s on the same row with the right signs. Turns use same-direction unique events within 90 minutes. Average the second-half RMS equally by month and weight timing by common events. Reports retain the first halves and partial Toland support. All estimates are reconstructions. No forecast issue date applies.

Positive current runs inland. G is the lower west minus east conductivity divided by the chord, 5,876.82 m west of Van Sickle and 10,988.20 m east. Bay Point and Van Sickle use the western chord. With lower speed U + δ and upper U − δ, tidal straining produces 2δG. The signed rule reduces ordinary stirring only for previous simulated δ times current G greater than zero. For stable water N² = 2 g β J / H, where J is lower minus upper conductivity and β = 0.00075/1500. Multiply 8w/(15H) by min(1, w/(0.1 H N)) when the switch is on. The lagged friction speed w relaxes toward sqrt(9.81)/50 times absolute U exactly as in the [earlier rule](../bay_bed_density_20261229/overturn.py).

The [scalar experiment](diffusion.py) adapts [Pacanowski and Philander (1981)](https://journals.ametsoc.org/view/journals/phoc/11/11/1520-0485_1981_011_1443_povmin_2_0_co_2.xml) and compares an [Osborn (1980)](https://journals.ametsoc.org/view/journals/phoc/10/1/1520-0485_1980_010_0083_eotlro_2_0_co_2.xml) mixing limit. The latter substitutes a bed-friction proxy for dissipation. Neither coefficient set was fitted here.

In [the two-way correction](feedback.cpp.txt), use 12 layers, 60 seconds, median pressure height H, Chézy 50 and the logarithmic bed variant. The previous simulated vertical half means provide J. Solve the implicit vertical pressure, viscosity and bed-stress equation and impose zero mean anomaly. Add (δ minus the profile's lower half anomaly) times (2 − 4z/H) at each cell center z above bed. The corrected profile now matches both coarse half transports. Use that same velocity anomaly times G for the scalar tendency. Solve the implicit vertical scalar diffusion and pool unstable adjacent layers. In [the finite supply version](supply.cpp.txt) scale the anomalies about zero by at most the absolute end difference divided by their range. Preserve nonnegative concentration around the imposed midpoint and audit every residual. The external mean itself is not transported. The renewal variant accounts for the imported and exported mean before removing it.

Sample conductivity at 4 and 30 ft above bed at Bay Point. CM31 lacks a verified upper location. Toland uses an approximate half difference and has no known upper height. Velocity samples use the actual bin centers relative to the transducer, treated as a bed reference in the sensitivity. A 15-minute current record cannot validate sub-minute gains. Repeated development windows and sensitivity to initial conditions rule out an operational verdict.

## File and control key

- [The 12-cell supply driver](supply.py) calls [supply.cpp.txt](supply.cpp.txt). To duplicate the bounded trial call the driver with 12 cells, mode 1, the station chord L and bounds abs(G) L. The integration uses 60-second substeps with the current 15-minute measurement fixed. Each new sequence starts vertically uniform. A zero gradient can collapse the salt profile under this rule. Its apparent success is not evidence that the real water instantly homogenizes.
- [The reference column](column_run.py) uses equal halves, w updated over 900 seconds and actual sampled thickness. The coupled split control advances the full scalar source before exponential relaxation using the signed momentum rate. The ordinary control uses the original velocity-only relaxation. These reconstruct pressure and chemistry under measured forcing rather than replaying a network run.
- [Independent forcing](retest.py) changes gradient and range limits while retaining the observed mean, station coverage and selected pressure height. Local EC values do not enter the two remote integrations. Time masks still require local measurement support. The prior-mean score uses the first half of the same window and does not infer late availability.
- The [station reports](supply.json) retain separate first and second halves, counts, missing support, false detections recoverable as predicted opposing count minus correct, and within-run residuals. For Van Sickle the jump is a model diagnostic only. In the [grouped table](checks.txt) a dash marks unscored values. The first source archive and the study report names are given above. Keep all historical periods outside the designated dates closed.
