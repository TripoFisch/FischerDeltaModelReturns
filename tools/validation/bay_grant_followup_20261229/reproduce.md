# Offline reproduction

All calculations used one numerical thread on the research guest. No station record was re-downloaded. To inspect the saved results using NumPy, run `python -B report.py` in this directory. It reproduces the equal-month summaries and sensitivity to omitting any one calendar block.

## Inputs

Use an LF checkout. Set ROOT to the repository containing `tools/validation` and USGS to the separately preserved directory holding the original JSON responses. Python 3.13.5 and NumPy 2.5.5 were used. Exact floating-point comparisons may require the original numerical libraries. See [initial source hashes](protocol.json), [expanded source hashes](extra.json) and [smaller network](bypass-protocol.json). They name every input and pin the original study programs and registration records. The only new external numbers are the [92 paired operating days](term91.csv), with source links and column numbers in [operations.md](operations.md).

The earlier public USGS receipt files contain the original URLs and counts for [2016](../bay_reaches_20261229/discharge-archive-2016.json), [2019](../bay_reaches_20261229/flow-earlier-2019.json), [2020](../bay_reaches_20261229/discharge-archive-2020.json), [2021](../bay_reaches_20261229/flow-earlier-2021.json), [2022](../bay_reaches_20261229/discharge-archive-2022.json), [2023](../bay_reaches_20261229/discharge-archive-2023.json), [2024](../bay_reaches_20261229/discharge-archive-2024.json) and [2026](../bay_reaches_20261229/discharge-archive-2026.json). Revisions mean a later query may not reconstruct those bytes. There is no 2025 test.

## Run

Work on a disposable copy and keep the existing results. From the study folder, with the above paths set, run each stage as a separate process.

```sh
export OPENBLAS_NUM_THREADS=1 OMP_NUM_THREADS=1 MKL_NUM_THREADS=1
python -B -W error grant_run.py verify
python -B -W error intake.py verify
python -B -W error rerun.py verify
python -B -W error report.py
```

Each verification compares its inputs and recalculated numerical outputs to the stored files. The three stage records are [main](evaluated.json), [intake](intake-seal.json) and [smaller network](bypass-seal.json). The original lab sequence used lock, evaluate and verify. Do not issue a new lock over completed results.

The first attempt at the smaller network stopped before producing results. The channel reader was handed a one-dimensional clock vector alongside two-dimensional water measurements. The [correction](rerun.py) passes only water arrays into that reader and preserves the clock for the tidal forecast. Its [separate seal](driver.json) preserves the first program and its original plan. No test threshold, data, fit or comparison changed. The completed trial reproduced byte for byte.

Each fit is a historical diagnostic. The archived measurements can include late revisions. Only the short-lead estimates enforce prospective time ordering. Even those estimates cannot verify the actual reporting delay. No production component reads these files.
