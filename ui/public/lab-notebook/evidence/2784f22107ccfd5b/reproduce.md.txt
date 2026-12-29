# Replaying the current and density tests

Study date 29 December 2026. The source baseline was `c7528f391d6f34355248e2d72a330c2e25ad8f4c`. Computation used Python 3.13.5, NumPy 2.5.5 and a single CPU per task. No operational model, calibration or production output was changed.

## Check the included evidence

From this folder run `python -B quickcheck.py` with standard Python. It requires no network or raw readings. Compare the output to [checks.txt](checks.txt). It verifies the registered plan and code hashes, rotations, gradients, masks, matched denominators and grouped summaries. Raw scores cannot be recovered from aggregates alone. The seals establish file identity, not an independent timestamp. Each plan was saved before its respective calculation. The sequence was bearing and gradient, response, triangle and buoyancy, path and work, strain, then overturn. Later plans draw on the earlier results. All periods are development data. A formatting check on the metadata and bearing readers required use of a context-safe writer before first successful execution.

## Sources and private scratch

1. Use an empty scratch directory with siblings `bed-observed/raw`, `motion/cdec` and `bed-density/out`. Set the environment variable `ST` to the absolute path of `bed-density`. Copy this folder to `$ST/out` and work there. Preserve the original receipts and JSON reports separately. The programs write new evidence in the current directory and the velocity pairs under `$ST`. Never run them over published evidence.
2. Use [Stumpner and Violette (2025), USGS](https://doi.org/10.5066/P14QSDXY), the up-looking acoustic Doppler current profiles, CC0 1.0. Save the published ZIP as `bed-observed/raw/observed.zip`. Check the source and identity in [inputs.json](inputs.json). No need to unpack. Only timestamp indices and static ranges identify the allowed records. Only profiles in the first 28 UTC days of August 2021, January 2022 and August 2022 are decoded for analysis. August 2013 lacks these profilers. Do not open any other campaigns. The checksum covers the entire original archive.
3. For the USGS Water Data API use [water.json](water.json) and [sensors.json](sensors.json) as receipt and metadata indexes. Approved instantaneous 00095 records are specific conductance at 25 °C. Queries include two prior days of conductivity alone. [fetch.py](fetch.py) and [meta.py](meta.py) are the only network steps. They preserve local raw caches, wait between requests and stop on HTTP errors. A provider revision or changed JSON order can alter a hash. Preserve any revision separately and label a new analysis if the included identities cannot be matched. Never overwrite a discrepant source to force a pass.
4. For the CDEC regional comparison use the six exact [DWR responses indexed here](regional.json), each saved in `motion/cdec` under its key with extension `.json`. Copy the same index to `motion/conductance-receipts.json`. These are the open months from [the regional experiment](../bay_layer_motion_20261229/head.py). Source bytes and receipts must match. Use its fixed PST clock and provider flags. Require 20 valid hourly MRZ or 80 quarter-hour MAL readings in the last 25 hours. This comparator remains sensitive to the CDEC clock convention. No shift was optimized against outcomes.

```sh
# Working in a fresh private copy with ST already set.
python -B fetch.py
python -B meta.py
python -B bearing.py
python -B gradient.py
python -B compare.py
python -B alternatives.py
python -B strain.py
python -B overturn.py
python -B quickcheck.py
```

Compare numerical reports to the originals. Floating-point roundoff can differ by BLAS implementation. The check expects the exact pinned inputs, including the original bearing report used in subsequent seals. Keep any regenerated results separate.

## Sampling and interpretation

[Station metadata](inputs.json) give gauge positions in decimal degrees. These are nearby named instruments, with no claim of the same mooring or cross-channel environment as the profiler. At each gauge use the two USGS time-series IDs in [sensors.json](sensors.json). The first analysis series is the lower instrument 4 ft from the bed. Its companion is 30 ft from the bed at CM24 and upper BGC with unspecified height at TOL. At CM31 it is an unlabeled secondary record. The two-sensor mean there is only a sensitivity. Preserve UTC offsets in the API and add eight hours to the profile timestamps published in PST. Require approved, unqualified conductivity on a 15-minute clock in 1–60,000 µS/cm. Require at least 90 of 100 samples in 25-hour means, with no interpolation. Test adverse errors by reducing the larger candidate by 5% and increasing its counterpart by 5%, or vice versa for the opposite sign. These are scenarios without a manufacturer accuracy claim. The ±15-minute shifts and the worst-case sensor bound containing the next sample are retrospective diagnostics, never forecast inputs.

Use complete rows in the longest contiguous span of at least five 0.30 m bins having 90% coverage among wet profiles. Keep ranges under 85% of the water height above the instrument and valid component magnitudes under 6 m/s. Exclude incomplete selected rows. Divide an odd center bin equally between the two halves. In the bearing regression the two half-column direction checks omit the center. Orient the covariance axis downstream against the released along-channel direction. The sensor geometry gives straight-line chords using a local spherical projection, Earth radius 6,371 km. No geographic bearing is inferred from a station name.

The model uses sampled thickness rather than total depth. Lower and upper velocities have equal and opposite departures from the measured two-half mean. The velocity RMSE equals the RMS of the error in half that difference. Equal weights apply to supported site-month errors, with two pair-specific estimates at CM31 in the first local comparison. That first comparison requires both sensor streams and can double-count the same observed current. The separate adjacent and later tests use one pair per site. Each comparison reuses the exact support and gap resets across its methods. Require 1,076 of 1,344 possible rows in each half. First and second halves retain continuous state except at gaps. Summaries score the second. All partial records remain in JSON. CM31 in August 2021 and TOL in August 2022 have no usable bins. TOL in January 2022 lacks enough coincident conductivity early in the period. Its August 2021 velocity record is partial.

The [earlier detector](../bay_bed_observed_20261229/observed.py) checks a direct sign change, two samples on each side, 0.02 m/s confirmation and no intervening missing data. Match each direction and layer separately within 90 minutes, rejecting ambiguities. Timing MAE weights each common event equally. Missing matches and unmatched predictions are separate counts. Held-out seasons, protected gate and salinity experiments and other regions are outside this study. No raw readings are included.
