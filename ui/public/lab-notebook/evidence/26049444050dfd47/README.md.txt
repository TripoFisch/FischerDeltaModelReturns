# Calendar boundary verification

The forecast's daily file clock is fixed Pacific Standard Time (UTC−08). Civil daylight saving changes do not move it. The model's last advertised sample is at its own origin plus fourteen days. The actual publication receipt, rather than the input clock or the time written on a file, determines whether a forecast was available before a measurement. The trial verifies file extent and retains the existing scoring logic.

Run from a clean repository checkout with the Python dependencies and the DSM2 executable installed. Supply a private scratch directory and the matching runtime library path. The DSS fixture is temporary.

```sh
cd "$MODEL"
export PYTHONPATH="$MODEL/python"
export LD_LIBRARY_PATH="$DSM2/lib"
export TMPDIR="$WORK"
python tools/validation/fixed_pst_end_20261231/clock.py "$DSM2/bin/dsstool" "$WORK/clock.json"
cd python/tests
python -m pytest -q test_forecast_coverage.py test_dsm2_forecast_coverage.py test_dsm2_tidefile.py test_dsm2_fields.py test_dsm2.py test_dsm2_driver.py test_fvcom.py test_coast.py test_forecast.py test_forecast_origin.py test_version_exchange.py test_issued_hours.py test_ledger.py test_contest.py test_publication_receipt.py
```

The broad test run included the optional network exchange tests in the same private branch. The calendar utility and its own tests are independent of that option. The report contains known synthetic values only. Repeat the timing check on every new issue because individual components may have different production delays and coverage.
