# Reproducing the Alviso results

## Public checks

Use this directory with LF line endings. The only numerical dependency for the compact audit is NumPy. Run `python quickcheck.py`. It checks 13 manifests, recomputes physical storage stress, verifies archived selections, reconciles daily and pooled scores on common support and checks the recorded isolation results against the printed decisions. It makes no requests. [Expected output](checks.txt).

The [evidence index](sources.json) contains code, receipt and numerical report hashes. The [private archive manifest](bundle.json) lists raw responses and field traces by path, size and digest. The approved private archive `alviso-research-archive.tar.gz` is 43,529,584 bytes, SHA-256 `bed8efc522ebe5adcc64891b3cac4b863fda335feb765ae4784f4f2e36c460aa`. It stays outside Git. Weather fields are represented by their [retrieval records](weather.json) and [point series](forcing.json). No user credentials are required.

## Historical sources

* USGS [Alviso Slough](https://waterdata.usgs.gov/monitoring-location/USGS-11169750/) and [feeder](https://waterdata.usgs.gov/monitoring-location/USGS-372525121584701/). The 12 exact public URLs, times, unit inventories and body hashes are in [archive.json](archive.json) and [outage.json](outage.json). Empty discharge queries are part of this result. For a fresh retrieval take only the listed public URLs and honor the agency's rate limits. A service change may yield a different response. Preserve any new version separately. Historical acquisition code refuses further live requests outside the original quota reservation.
* The [USGS report receipt](receipt-a8.json) references the PDF used by [storage.py](storage.py). The text table is on physical PDF page 85. Figure 44 is on the following page. Its extraction frame and two independent raster scales are explicit in the script. Use the printed internal DOI for identification.
* [GEFSv12 retrospective control member](https://noaa-gefs-retrospective.s3.amazonaws.com/Description_of_reforecast_data.pdf) for 00 UTC on 15 and 29 July in both years. [get_weather.py](get_weather.py) records one temperature file for days 1–10 and one for days 10–16. For a complete air reconstruction, fetch the eight objects into the private weather folder using the exact filenames and digests in [weather.json](weather.json). The first forecast lead is held back to launch. [air_points.py](air_points.py) checks GRIB parameter, reference time, valid time, lead, height, control member, unit, spatial resolution and all four interpolation corners. The station points and nearest-cell sensitivity suffice for the subsequent replay. The archived air analysis used by the reforecast may include revised information.

## Full replay

The reference system used Python 3.13.5, NumPy 2.5.5, Rasterio 1.5.2, pypdfium2 5.16.1, Pillow 13.0.0 and Requests 2.34.2. Ruff 0.17.6 checked the scripts. Use one thread. Run the following in a fresh copy named `bay_alviso_20261229`, with a separate private scratch directory named `alviso` in `ST`. Use no production data. Preserve prior output outside this copy. Scripts write once only.

1. Stage `research/` with the archived public USGS GeoJSON bodies, individual receipts and reservation markers. Stage `lab/a8.pdf`, and create no other files in `lab/` for this replay. Keep the committed station and weather receipts. If the raw station responses are unavailable, their digests and aggregate results support the public checks above, but they cannot regenerate an observation.
2. To check raw station and weather sources, run `python fetch_gates.py` and `python outage.py` in default offline mode. For PDF and GRIB extraction, start without budget.json or forcing.json in the working copy and run `python storage.py` and `python air_points.py`. The latter needs both the archived per-file weather receipts and GRIBs. Otherwise use the committed reduced products. Both require the original receipts and registered digests.
3. For a field replay start without clock.json, development.json, alternate.json, transfer.json, reserved.json or audit.json in the scratch copy. Keep their original manifests as checks. Run in order from the study directory.

```sh
export OPENBLAS_NUM_THREADS=1 OMP_NUM_THREADS=1
python meter_support.py
python retry.py development
python alternatives.py alternate
python retry.py transfer
python alternatives.py reserved
python isolation.py
python quickcheck.py
```

[trial.py](trial.py) originally stopped before any forecasts because Python coordinate tuples compared unequal to JSON arrays. [retry.py](retry.py) performs the lossless coordinate normalization, covered by [repair.sha256](repair.sha256). All three 2016 field series matched in full after conversion. No code or forecast coefficients in the original frozen script were replaced.

The 2016 stage filters by year before converting station magnitudes. [transfer.sha256](transfer.sha256) and [reserved.sha256](reserved.sha256) fix both sets of 2016 choices before the 2017 runs. If a regeneration differs at the byte level, keep it separate and investigate before comparison. Rounding or compressed array metadata can vary between systems. The public calculations use a 0.000002°C tolerance for already rounded RMSE. Internal checks deliberately require the original digest chain.

## Interpreting results

[trial.py](trial.py) predicts one complete vector per method, then compares the same approved times within a case. One nominal interval contains 96 samples per day. The half-open target requires actual timestamps from launch to just before day 15. The primary and stress results remain separate. The last row of each registered ranking is retained even if it fails. The lowest development error in a rejected family is labeled `contrast`, with `selected` null. That contrast cannot qualify on a later result.

In the detailed reports, `groups` means days 1–3, 4–7, 8–14, 1–10 and 11–14 respectively. Bias is forecast minus measurement. `rms_timing` is RMS after removing mean bias, combining phase and amplitude error. `high` and `low` split at observed 90th and 10th percentiles, retaining ties. Degree-hours sum positive temperature above 24°C on matched intervals only. Warm and cool name the sign of the **modeled** air anomaly. Site and launch pooling weights each valid reading equally and does not imply statistical independence. The daily range sensitivity in [alternatives.py](alternatives.py) uses the modeled daily air range and hence also needs the entire predicted day at issue.

The [isolation check](isolation.py) reloads originals only after all decisions. It replaces all water readings from the instant of each launch with a sentinel in a copy, keeps forcing fixed and checks each replayed temperature and conductance against its untouched private trace. It compares each issue against the same earlier measurements the original model could access. It cannot certify historical publication latency or turn the meteorological reforecasts into issued guidance.
