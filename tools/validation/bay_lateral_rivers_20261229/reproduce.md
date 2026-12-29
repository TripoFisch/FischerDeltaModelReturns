# Reproduce the distributed cross-section tests

Keep the public evidence unchanged. A direct check in this directory, using Python 3.13 with assertions enabled, does not require a network connection or the original survey document.

```sh
python -B verify_lateral.py public
```

For the numerical replay use a disposable directory under the same repository structure. The scripts generate result files. Use a scratch copy of the full study directory alongside the earlier bay_compound_flume_20261229 evidence. The companion input archive from the earlier compound-flume experiment contains wark.bin and wark.receipt. Restore those two files in a separate directory. The original thesis is available through the [University of Glasgow](https://theses.gla.ac.uk/75709/). No original document is redistributed here. An exact offline reproduction needs the matching document bytes and receipt. Check the recorded digest and preserve the preflight record.

Set ROOT to the source checkout and SCR to the directory holding the two restored inputs. Use Python and compatible dependencies as listed in receipts.json. Make fdmr_py available on the import path. Numerical optimizers, linear algebra packages and the PDF text parser can yield different bytes across machines. A different result must be investigated without overwriting the registered checksums.

Run in that separate study copy with network access disabled. The preflight lock is verified during replay. Its creation step must never be repeated against the evidence. The code first checks the published profile cards and geometry invariants, fits the three laboratory calibration sections and replays all development comparisons. It then checks that the original hashes still match before evaluating the eight field sections. A final reporting script describes the predeclared boundary comparisons and second Severn roughness interpretation.

```sh
set -eu
export ROOT SCR
export OPENBLAS_NUM_THREADS=1 OMP_NUM_THREADS=1 MKL_NUM_THREADS=1
export PYTHONPATH="$PWD:$ROOT/python:$ROOT/tools/validation/bay_compound_flume_20261229:$PYTHONPATH"
python -B verify_lateral.py input
python -B lt_sources.py
python -B lt_invariants.py
python -B lt_calibrate.py
python -B lt_score.py development
python -B lt_checks.py development
python -B lt_control.py development
python -B lt_lock.py check
python -B lt_score.py field
python -B lt_checks.py field
python -B lt_control.py field
python -B lt_lock.py check
python -B lt_appendix.py
python -B verify_lateral.py all
```

Use LF line endings for public-source byte hashes. The original laboratory and field results are checked separately from the raw source and its receipt.
