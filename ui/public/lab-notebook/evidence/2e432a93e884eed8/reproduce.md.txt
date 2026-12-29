# Replay the freshwater and timing tests

## Verify public evidence without an agency request

Use Python 3.11 or later, NumPy and this directory. Run `python quickcheck.py` with assertions enabled. Compare its output with [checks.txt](checks.txt). The offline audit normalizes Windows line endings in text before checking SHA-256. It verifies ten input manifests, the four-channel comparison windows, causal issue boundaries and the error metrics on each eligible lead. Source-level reconstruction requires the original LF files.

[The input index](sources.json) records donor paths and analysis files. [The private input inventory](bundle.json) covers the three original public DTO receipts and the unsupported diagnostic's empty arrays. The raw station extracts stay outside Git. The signed-difference arrays are public. These are paired scores and diagnostics, with no current-model output asserted.

### Reading the arrays

Use `np.load(path, allow_pickle=False)`. An ordinal date is a Python `date.toordinal()` value. Signed differences are estimate minus target in m³/s. Unavailable support is NaN. RMS averages the squared differences before taking a square root. Relative discrepancy is mean absolute difference divided by mean absolute target. A win means a strictly smaller absolute error. The JSON summaries provide method order, eligible counts, issue clocks, and the exact rules and thresholds are in the separate plans.

| Evidence | Coordinates and comparisons |
| --- | --- |
| [Four-channel errors](four-errors.npz) | Keys combine quality, clock and Dutch variant. Rows follow the dates in [sensitivity.json](sensitivity.json). Columns follow its `signed_difference_keys`. The target is the filtered signed sum. |
| [Original issue errors](outlook-errors.npz) | Each of `Dayflow`, `DTO` and `four_provisional` has axes delay, launch, method, day 1–14. `launch_ordinal` is the first target day. `limits_ordinal` gives the last accepted DTO label, then the latest matched analogue endpoint. A negative endpoint means hold. |
| [Recession and ensemble](drainage-errors.npz) | Same axes. For each delay, `parameters` stores the background and retention per issue. Weights have launch, method and daily lead axes. The four methods in order are median, damped trend, analogue and drainage. `last_match_ordinal` is the last target actually available to weight estimation. |
| [Runner fallback](week-errors.npz) | Same three targets, delay, launch and method, restricted to days 3–14 on originally complete 14-day issues. Here `hold` always means the runner's seven-day fallback. |
| [Forecast completion](short-errors.npz) and [causal filtering](early-errors.npz) | Each key includes a target and an assumed delay in hours. Rows follow the matching `dates` array, then method and lead 1–14. Known kernel fractions are in the first file. The [filter details](early.json) store coefficients in order from newest to oldest. |

## Restore measurements before rerunning

Use a disposable LF copy with the original repository's Python packages and native bindings, NumPy, SciPy and timezone data. Keep the existing evidence unchanged and use a separate empty scratch area. Confirm each dependency against [the input index](sources.json). A reissued series with changed values or flags belongs in a new experiment.

1. The [requested URLs and hashes](dto-requests.json) describe three public CDEC responses. Keep them as `dto-2021.json`, `dto-2023.json` and `dto-2024.json` under `$ST/lab`. The [bounded retrieval script](daily_receipts.py) demonstrates the original query. It intentionally refuses to replace existing responses. The original retrieval log remains part of the manifest even if the same bytes can be fetched again.
2. Restore the four water-year [Dayflow files](../bay_shoal_20261229/dayflow-api.json) in `$BANK/dayflow-api`. Water year 2022 includes the last calendar quarter of 2021. Exclude calendar 2022 before comparisons. Use the earlier [freshwater accounting code and metadata](../bay_shoal_20261229/README.md).
3. Preserve the [four authorized USGS stations and 2024 request hashes](four-receipts.json) exactly under `$RESEARCH/build/bay/discharge`. Quarter-hour access is restricted to these 24 files. [Source definitions](sources.md) document stations, units and clocks. Without these bytes the historical four-channel comparisons remain unsupported.
4. In a new working copy of this study place the Python scripts, ten `.sha256` lists, plans, [test correction](recession-correction.md), `runner-digest.txt` and `dto-requests.json`. Generated scores should be absent. Ensure `$ROOT` identifies the repository itself and `$RESEARCH` its separate computational workspace. Commands assume the study's original directory layout.

```sh
export V="$ROOT/tools/validation"
export SHOAL="$V/bay_shoal_20261229" BANK="$RESEARCH/build/shoal"
export SS="$V/bay_outlet_20261229" ST="$RESEARCH/build/outlet"
export PYTHONPATH="$SS:$SHOAL:$ROOT/python:$PYTHONPATH"
export OPENBLAS_NUM_THREADS=1 MKL_NUM_THREADS=1 OMP_NUM_THREADS=1
mkdir -p "$ST/research" "$ST/lab"
cd "$SS"
python dto.py
python gauges.py check
```

The historical `python gauges.py score` is expected to stop on a nonfinite empty mean. The script writes `four-receipts.json` first. The original strict JSON exception means **zero approved days**. It does not warrant use of a zero-valued Dutch Slough series. Verify that specific cause before continuing. [The status audit](status_audit.py) stores null where the mean has no support. Preserve this failure separately. Alternatively restore the original verified `four-receipts.json` and run the status audit.

```sh
python status_audit.py
python provisional.py
python issuance.py
python drain_check.py
python nowcast.py
python notches.py
python weekly.py
python quickcheck.py
```

The original standalone `python recession.py` has a synthetic input assumption that failed before scoring. [The correction](recession-correction.md) replaces only the fixture and explicitly tests both sides of the background threshold. [drain_check.py](drain_check.py) invokes the same frozen forecasting method. The later [weekly branch test](weekly.py) verifies a source digest, reproduces every earlier signed outcome, uses a mock daily retrieval and stops inside the fit probe. It reads no operational store, makes no publication and supplies no network projection.

A changed BLAS implementation, provider revision, timestamp representation or library version may alter exact byte identities. The score files are intentionally locked across stages. Differences require a separately identified reproduction.
