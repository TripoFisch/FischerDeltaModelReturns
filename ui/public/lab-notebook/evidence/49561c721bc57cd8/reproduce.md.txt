# From the seasonal archives to the paired scores

## Inspect the published scores

Use `python quickcheck.py` in the evidence directory. Python 3.11 or later is sufficient. It verifies the 13 original and follow-up input manifests, incomplete March weather support, the restored weather and cutoff, the primary squared-error and exposure arithmetic, the empty 24°C exposure comparison and the separate issue-level checks. Use [checks.txt](checks.txt) for the original run.

The primary model freeze was [hypotheses.sha256](hypotheses.sha256), SHA-256 `bf94a1e883c89edc8c71a484766db31eba063d2bda4d6b76259d40a609b2fa4f`. The [subsequent weather freeze](additional.sha256) has SHA-256 `cf36cde86c41d27ee6277f5af8c823907c383d8cf535f150be4c140ad9aa047f`. Review [the first forecast records](weather.json) and [the three additional requests](additional.json) independently. Total retrieved weather content was 254,256,813 bytes. Use the stamped URL, control member, UTC origin, valid hour, modification time, units and SHA-256. An earlier forecast was reconstructed later. No historical operational availability is inferred.

## Numerical replay in a clean workspace

Use the Python dependencies of [the Alviso study](../bay_alviso_20261229/reproduce.md). The original numerical runs used one thread on the designated compute guest. Set ALVISO to a clean copy of the prior study with the files specified by seasonal_inputs.py. A8WORK should name its private directory ending in alviso. Add both the new study directory and ALVISO to PYTHONPATH, in that order. Use a working directory named bay_seasons_20261229 with LF line endings. Set ST to a fresh private directory ending in seasons. Copy the frozen Python files, plans, SHA-256 manifests and these public inputs to the working directory.

- water.json, weather.json, clock.json, forcing.json
- additional.json, wednesday.json

Keep the original reports read-only somewhere else. The private compressed archive `seasons-research-archive.tar.gz` has SHA-256 `33c456a4d0aa6b50c946b8d5850227af38850631fbfb17de8391bd84e65ad213`. It includes the four original USGS responses, receipts, paired vectors, observations and weather receipts. Check the [member list](bundle.json) before extraction. Restore the research directory under ST. Create an empty lab directory under ST and keep the paired-vector originals separate. These trials do not require a new network request.

1. Verify `sha256sum -c hypotheses.sha256`. Optionally reconstruct water.json in another empty copy using `python seasonal_water.py --replay`. For the published station-only and weather calculations use the frozen reduced station temperatures in forcing.json and wednesday.json. If rebuilding them separately, retrieve only complete GRIB objects from the public NOAA URLs, verify each file and reconstruct with seasonal_forcing.py and day_forcing.py. The raw NOAA grids are outside the compact archive.
2. Run `python seasonal_score.py 2016` then `python seasonal_score.py 2017`. The original reporting script stopped at a count assertion. Its source remains untouched. Use `python publish.py` to require 40 paired issue checks and 80 underlying site windows, verify the one-line difference and publish report.json.
3. Run `python day_pairs.py`. It reads the complete March weather in the separate supplement and verifies the 520 prior nonweather forecasts exactly. The supplemental files are repeated.json and review.json. Run `python quickcheck.py` after these outputs exist.
4. For full numerical equivalence check any differing time, quality flag, weather field, raster interpolation, library or BLAS version before interpreting a failure. Files load only when upstream digests match. Historical agency responses can change, so an updated download may require a separate run and its own manifests.

The source acquisition scripts retain the one-use limits from this study. Their live paths are outside the offline replay. [sources.json](sources.json) identifies every scientific input including the original Alviso code.
