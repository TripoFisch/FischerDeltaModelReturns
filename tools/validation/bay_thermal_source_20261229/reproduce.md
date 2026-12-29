# Reproducing the upstream challenge

Use the [first December 29 weather reconstruction](../bay_heatwaves_20261229/reproduce.md) in a disposable workspace. Keep its earlier studies and the three shared transfer arrays. Restore its scratch calculations for the final return-to-Delta test. The upper forecast itself requires the earlier GEFS files in the [frozen input list](source-lock.json) and the archived station extractions. The study used Python 3.13.5 and NumPy 2.5.5.

Run the public file verification with `python -B verify_upper.py` from this study directory. The [receipt](receipts.json) lists all source, output and separate input digests. The [lock](source-lock.json) was written at 01:27:18 UTC on December 29, 2026 before retrieving the station challenge data. The acquisition began at 01:27:42 UTC. The lock covers the original comparison scripts, methods, 2021–22 fits, prior regional air data and all initial and development records. The after-the-fact analyses have their own protocols. The original lock must not be recreated.

For a byte-for-byte replay the associated research archive `thermal-source-inputs-20261229.tar` contains unmodified CDEC JSON responses by year inside ZIP files, six USGS responses and derived hourly arrays. The raw acquisition cache is separate from Git. Verify its contents and the archive member digests before using the data, extracting only the names in the separate list. To make a new extraction, the [CDEC script](collect_source.py) and [USGS script](collect_upper.py) show the exact URLs. New agency responses may differ. Preserve revised data as a different experiment and never overwrite the archived lock to accept a mismatch.

Frozen acquisition receipts cover CDEC [2021](source-2021.json), [2022](source-2022.json), [2023](source-2023.json), [2024](source-2024.json) and [2026](source-2026.json). The [USGS archive index](usgs-sources.json) is a post-challenge source. No credentials are required to inspect public station URLs. Water-measurement arrival times are unknown. All observation corrections are retrospective.

Restore the separate inputs in the study directory in a scratch copy. Starting from the workspace paths from the prior weather study, run the following. No network activity occurs in this replay.

```sh
export EXP="$VAL/bay_thermal_source_20261229"
export PYTHONPATH="$EXP:$PYTHONPATH"
mkdir -p "$RESEARCH/build/thermal-source"
cd "$EXP"
python -B verify_upper.py all
python -B clock_source.py rebuild
for part in development challenge
do
    python -B clock_source.py "$part"
    python -B score_source.py "$part"
    python -B evaluate_source.py "$part"
done
python -B report_upper.py
python -B audit_upper.py
python -B diagnostics_upper.py
python -B inflow_upper.py
python -B delta_upper.py
python -B verify_upper.py all
```

Both original and repeated calculations recovered the identical 46 numerical and input-file hashes, including raw archives. In a separate [future-data test](causality.json), we changed subsequent water observations in memory, compared the entire input prefix and reconstructed all forecasts through the middle issue of each season. The test reran under all three clock assumptions. Interval limits also stayed unchanged after removing verification information ending at or beyond that issue.

The notebook links include the scripts for each experiment. Reproduction hashes apply to LF line endings. Exact array and archive bytes may depend on the Python, compression and numerical environments. The response archives are retained privately to preserve the source data as retrieved. Source notices are available at [California DWR](https://water.ca.gov/Conditions-of-Use) and [USGS](https://www.usgs.gov/data-management/data-licensing).
