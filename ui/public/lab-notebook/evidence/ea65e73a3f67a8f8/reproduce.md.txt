# Reproducing the seasonal transfer

Run `python -B verify_final.py public` in this folder with the original LF line endings for the public evidence check. The host retains six initial and three post-comparison plans. [pre.json](pre.json) records the station metadata, 24 public queries, dependencies, initial algorithms and synthetic checks before the first new window was read. [evaluated.json](evaluated.json) adds the later support and post-comparison trials. Reproduce the original results with the archived bytes. A later revised public query that no longer matches its receipt is new evidence.

Use Python and dependency versions in [receipts.json](receipts.json), with ROOT set to the repository and VAL to its tools/validation directory. Restore the 24 binary files and adjacent receipt files from the private winter archive under SCR and the named station records from the earlier outlet archive under OFRAW. For the second round restore the inputs marked RAWST, OFRAW and GRCACHE following the [Feather ledger instructions](../bay_feather_ledger_20261229/reproduce.md). These variables always name input directories. Define BIOCACHE as the earlier forecast directory, as required by the shared loader. No separate biological arrays are read by the winter analysis.

In a disposable working copy, with the network disabled, execute the following.

```sh
set -eu
export OPENBLAS_NUM_THREADS=1 OMP_NUM_THREADS=1 MKL_NUM_THREADS=1
export PYTHONPATH="$ROOT/python:$VAL:$VAL/bay_gridley_boundary_20261229:$VAL/bay_feather_outlets_20261229:$VAL/bay_feather_ledger_20261229"
python -B verify_final.py all
python -B -W error fw_source.py check
python -B -W error fw_wave.py
python -B -W error fw_score.py
python -B -W error fw_quiet.py
python -B -W error fw_seal.py
python -B verify_final.py all
```

The station-level CDEC observations retain original JSON, including missing rows and status. The public reports record hashes, exact URLs, timing and coverage summaries. They do not redistribute the raw record. No replay command contacts a service or reissues the acquisition lock.
