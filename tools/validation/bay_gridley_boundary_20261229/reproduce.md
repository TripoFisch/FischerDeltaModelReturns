# Offline checks and replay

The study targets the Sturgeon 2.1.3 research tree. Use LF file endings. From this directory run `python -B verify_gridley.py public` using the standard library. This checks every listed local file against [the public receipt](receipts.json). It also detects unexpected top-level files. Do not rewrite the original [pre-winter lock](before.json) or the final receipt.

Numerical replay requires the matching research environment and source snapshots. We used CPython 3.13.5, NumPy 2.5.5, SciPy 1.18.1 and requests 2.34.2. The two separate research archives are outside Git. Each includes agency responses preserved for reproducibility. Agency revisions and computer-specific numerical differences can prevent byte-for-byte matching. The chosen issue URLs and labels are in the issued, water and clock files, and the alternate group audit. For reuse see [DWR conditions](https://water.ca.gov/Conditions-of-Use) and [NOAA's site terms](https://www.weather.gov/disclaimer).

1. In a disposable copy restore `thermal-source-inputs-20261229.tar` as described in [the upstream study](../bay_thermal_source_20261229/reproduce.md). Restore the prior water arrays unchanged. Run its `clock_source.py rebuild` to recover the compressed input cache.
2. Set `RESEARCH` to that temporary workspace, with the repository under `src`. Restore `gridley-boundary-inputs-20261229.tar.gz` to `$RESEARCH/build/gridley-boundary`. Verify the separate files using the checksums in the public receipt. Use only listed regular files.
3. Keep outbound access disabled. A cache miss is a failed reproduction. Never replace the historical verification with newly downloaded data.
4. Run the commands below. The replay writes only in the temporary study and its scratch space. Run the final check before accepting the output. A changed receipt requires investigation, never a new lock.

```sh
set -eu
export ROOT="$RESEARCH/src"
export VAL="$ROOT/tools/validation"
export SCR="$RESEARCH/build/gridley-boundary"
export RAWST="$RESEARCH/build/thermal-source/raw"
export PYTHONPATH="$ROOT/python:$VAL:${PYTHONPATH:-}"
export OPENBLAS_NUM_THREADS=1 OMP_NUM_THREADS=1 MKL_NUM_THREADS=1
cd "$VAL/bay_gridley_boundary_20261229"
python -B verify_gridley.py all
python -B gridley_sources.py 2023 2024 2026
python -B gridley_group.py
python -B gridley_issued.py open
python -B gridley_data.py open
python -B gridley_history.py open
python -B gridley_quality.py open
python -B gridley_release.py open
python -B gridley_packet.py open
python -B gridley_wave.py open
python -B gridley_endpoints.py open
python -B gridley_bench.py open
python -B gridley_spread.py open
python -B gridley_analogues.py open
python -B gridley_storage.py open
python -B gridley_transition.py open
python -B gridley_quiet.py open
python -B gridley_geometry.py open
python -B seal_gridley.py check
python -B gridley_sources.py winter
python -B gridley_issued.py winter
python -B gridley_data.py winter
python -B gridley_history.py winter
python -B gridley_quality.py winter
python -B gridley_release.py winter
python -B gridley_packet.py winter
python -B gridley_wave.py winter
python -B gridley_endpoints.py winter
python -B gridley_bench.py winter
python -B gridley_spread.py winter
python -B gridley_analogues.py winter
python -B gridley_storage.py winter
python -B gridley_transition.py winter
python -B gridley_quiet.py winter
python -B gridley_geometry.py winter
python -B verify_gridley.py all
```
