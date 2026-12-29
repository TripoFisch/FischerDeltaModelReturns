# Transfer to new instruments and a physical island wake

These are two separate tests. The field estimates use a 28-day history to project the next 14 days without future velocity. The tank calculation takes the instantaneous measured column mean as a known driver. Its errors measure the division of that flow between layers. Neither study provides a head-to-head comparison with a salt transport model.

## Field measurements

NOAA National Ocean Service, CO-OPS, [historical current survey](https://opendap.co-ops.nos.noaa.gov/axis/webservices/surveycurrents/index.jsp), [data service](https://api.tidesandcurrents.noaa.gov/api/prod/), [field definitions](https://api.tidesandcurrents.noaa.gov/api/prod/responseHelp.html). Accessed December 29, 2026. These calculations are independent and are not official NOAA products. The [request log](receipts.json) preserves the source URLs, retrieval times and checksums. [Instrument metadata](instrument.json) includes headings, depths and provider time limits. The [support table](support.csv) retains the stations outside the primary comparison.

Start with the [earlier layer study](../bay_cadence_20261229/reproduce.md) and keep its profile setup. Preserve the earlier instrument folder at ST and put the previous cadence and tide projection scripts and checked results under build/cadence and build/projections below RESEARCH. Use the same versions of Python, NumPy, pandas and SciPy, with one numerical library thread. Copy the scripts and expected checksums in this directory into new scratch. Keep the original evidence files separate for comparison.

```sh
export OPENBLAS_NUM_THREADS=1 OMP_NUM_THREADS=1
export PYTHONPATH="$ST/out:$RESEARCH/build/cadence:$RESEARCH/build/projections:$PYTHONPATH"
python -B download.py history
python -B issue.py history
python -B issue.py freeze
sha256sum -c forecast.sha256
python -B download.py targets
python -B issue.py targets
python -B verify_profiles.py
python -B slack.py
python -B earlier.py
sha256sum -c slack.sha256
sha256sum -c earlier.sha256
```

* The normal data script filters metadata before requesting all bins in weeks of seven dates. The separate history and targets commands in issue.py include the Grizzly Bay four-bin sensitivity. Each request checks its station and coverage when read. The initial freeze stopped at the time assertion because some Rockaway samples precede the provider’s first good timestamp. We excluded all out-of-bounds rows by provider metadata before forecasting, recording their counts. The training step reproduced every already-computed forecast array exactly. On verification the Point San Pablo record ended at its July 11 quality limit and failed the target bounds. None of these readings were substituted.
* Predictions are sealed for each of six possible offsets within a six-minute interval. A separate six-minute trajectory starts at each offset. At scoring use the trajectory that predicted the exact minute. One-minute clock changes at two sites gave an extra target each. Day and week boundaries use elapsed UTC minutes. Raw speed in cm/s is divided by 100 and projected along the reported flood heading. Missing or invalid directions at positive speeds are omitted. Zero stays zero. No interpolation replaces an absent profile. The two velocities represent equal halves of the sampled depths. The sensitivity test further restricts the usable column or changes the projection angle.
* The seven-frequency reference is lunar. The earlier [fixed comparison](../bay_cadence_20261229/spread.py) keeps the smaller shear in absolute value where the path median and delayed stress agree on sign. See agree in the tables. Opposing readings need at least 2 cm/s in either direction in **both** layers. Hits measure presence. The signed column also requires the correct direction at depth. False calls refer to presence. The timing diagnostic uses a unique corresponding turn within 90 minutes and charges 90 minutes for a missed measured turn. Day summaries require 80% support. Errors are in m/s and times in minutes. Each station contributes equally to the main velocity average. Spatial and temporal correlation rules out treating every reading as independent.
* Slack and earlier are subsequent development tests. The speed weight applied to the shear change is U²/(U²+S²) from predicted mean U and historical RMS half-difference S. Reverse is its complement. Error replaces S with the fitting-period RMS error in mean velocity. Cap instead constrains the increment to the magnitude of the harmonic shear. Replicate earlier.py on the exact same earlier 31 issues. It checks three previous control series before reporting results.
* The observation.sha256 manifest covers the original acquisitions and numerical rerun. On a new download, retrieval times in receipts.json will change. Compare per-response SHA-256 digests against the original log before comparing the other files in that manifest. The original prediction arrays were sealed before fetching target readings. Their digests depend on numerical library versions.

## Physical flume

Paul M. Branson (2025), [Laboratory 3D Velocity Fields of Shallow Island Wakes in Oscillatory Flow](https://doi.org/10.26182/wzfp-n564), University of Western Australia. The [repository](https://research-repository.uwa.edu.au/en/datasets/laboratory-3d-velocity-fields-of-shallow-island-wakes-in-oscillat/) lists CC BY-SA. Credit Branson for the original velocity measurements. The new wake summary tables report modifications consisting of spatial selection, layer averaging and numerical comparisons and are offered under the same CC BY-SA terms. The original NetCDF is excluded. The [file receipt](wake-source.json) pins the Run24 processing variant, size, archive identifier and checksum. The archive is about 60 GB. The source reader requests only its directory and the selected 125 MB file by explicit byte ranges, failing if range service is unavailable. Use netCDF4 with the same Python environment and a raw subfolder in the working directory.

```sh
mkdir -p raw
python -B wake_source.py
python -B wake.py
python -B wake_mix.py
sha256sum -c wake.sha256
```

The x velocity U dominates the first half of the record. The y component is V by its long name despite a duplicated standard name. The cylinder radius is half a diameter. Near spans radii over 0.5 through 1.5 diameters. Far is the rest of the measured fluid region. Both include times with the current in both directions. The twelve sampled heights run from 3 to 19.5 mm above the bed in 23 mm water. We used the strict common mask of complete columns, then repeated selected counts for image weights at least 0.9. The first 171 two-second frames provide initialization and a fundamental fit. Test on the remaining 172. Short records, correlated pixels, measurement weighting and small thresholds limit interpretation.

The harmonic solution follows by inserting sinusoidal forcing in the linear vertical diffusion equation. Its complex shape at height z is 1 − cosh(k(H−z))/cosh(kH), with k² equal to i times angular frequency divided by kinematic viscosity. It vanishes at the stationary bed and has zero derivative at the surface. Divide by its sampled mean. The time-domain alternative uses backward Euler at 24 and 48 levels. At each substep solve for a spatially uniform pressure acceleration to recover the imposed sampled mean. Substeps interpolate between the previous and current known means. Viscosity follows from the declared speed, diameter and Reynolds number. No salt measurements drive these calculations.

The additional mixing test diagonalizes the same discrete diffusion operator, verifies strictly negative eigenvalues and recovers the molecular solution. Vertical stirring estimates use the preceding bed slope, a parabolic length and optional viscous wall damping. Horizontal stirring estimates use gradients of both measured horizontal components. Missing neighboring columns reduce the common footprint. The reported layer RMS is equal to the RMS of the half-difference error because the measured mean is imposed throughout. Positive measured lead means the lower half turns first. Here toward is the sign of x motion after the turn. Match unique same-direction turns within a quarter period of the measured mean crossing, charging that interval for a missed pair. The first sign test requires two samples on each side. A 5% threshold denotes 5% of the reported speed scale for each layer. The stricter signed hit definition in the flume also counts a reversed assignment as a false call.
