# Reproduce the archived-grid tests

Run `python quickcheck.py` here with Python 3.11 or later and NumPy. It uses the adjacent [compact audit](../bay_prism_20261229/quickcheck.py). [Expected output](checks.txt) covers input digests, every retained frequency's conservation errors, rejected gauge support and the [per-launch error sums](issue-sums.npz) identified by [their index](issue-sums.json). An early display-only audit counted missing meter rows as if each carried a pass flag. The final check counts eligible rows only. Trial files and the frozen scoring procedure are unchanged.

## Inputs

The exact [source index](sources.json) and [private research bundle receipt](bundle.json) record the original checksums. Use an isolated checkout and scratch directory with the [earlier prism environment](../bay_prism_20261229/reproduce.md), the checked Bay region shoreline, SciPy, PyProj, Shapely, Matplotlib, UTide and the unmodified Sturgeon Python packages. Reproduce the [shoal input inventory](../bay_shoal_20261229/stress-inputs.json). This test reuses the geometry and harmonic utilities from that study. It does not read its daily flow accounts.

- Restore [the earlier NOAA catalogue](../bay_shelf_20261229/ncei.json) as `$RESEARCH/build/shelf/ofs/tds-01`. Check the identity of the January 2021 index. Restore the prior station observations, astronomical fits, survey controls and scratch files as in [the historical replay](../bay_prism_20261229/reproduce.md).
- Restore `raw/types`, `raw/units` and `raw/geometry` below the new scratch directory using [the acquisition receipt](mesh-requests.json). The static file belongs to the 09 UTC 5 January 2021 cycle. For independent replication in a fresh copy with a new empty raw directory and no ledger, run `python fetch_grid.py headers` followed by `python fetch_grid.py data`. The second request permits only the seven time-independent variables. If any digest changes, record a new run rather than silently reusing the original decisions.
- Use the [Bay configuration](../../../regions/sf-bay-delta/bay.toml) and [native mesh package](../../../python/fdmr_plugins/fvcom/mesh.py). The same mesh archive is used throughout. It supplies geometry. No archived interior velocity, water level, model initialization or boundary-time series enters the tide calculation from that file.

## Clean replay

Keep the scripts, plans, receipts and stage hashes in place in the disposable copy. Start without any existing trial, score or output files. Some scripts deliberately refuse to overwrite earlier results. Set the paths as in the earlier replay.

```sh
export PRISM="$V/bay_prism_20261229" ATLAS="$RESEARCH/build/prism"
export SHOAL="$V/bay_shoal_20261229" BANK="$RESEARCH/build/shoal"
export SS="$V/bay_fvcom_20261229" ST="$RESEARCH/build/bayfvcom"
export PYTHONPATH="$SS:$SHOAL:$PRISM:$PYTHONPATH" MPLCONFIGDIR="$ST/mpl"
export OPENBLAS_NUM_THREADS=1 OMP_NUM_THREADS=1 MKL_NUM_THREADS=1
cd "$SS"
sha256sum -c baseline.sha256
python native_grid.py
python hydraulic_checks.py
sha256sum -c benchmark.sha256
python triangle_modes.py 2022
python triangle_modes.py 2020
python bay_scores.py
python pockets.py
python footprint.py
python turn_plot.py
python quickcheck.py
```

The unrepaired grid must stop at Redwood City in both tidal runs. This is an expected failure. A different missing site or signal means the reproduction is incomplete. Exact hashes of sparse solves, compressed files and the triangulation can depend on the software stack. Recheck geometry, source provenance and all comparison rows before interpreting any difference.
