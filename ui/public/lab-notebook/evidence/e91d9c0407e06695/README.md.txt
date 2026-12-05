# Bay-owned nearshore current contest

Read [RESULTS.md](RESULTS.md), the frozen [plan](plan.json), the complete
[scores](evidence/results.json) and [coverage stages](evidence/coverage.json).
This adds an omitted geographic control comparison, not a new carrier.

## Offline public reproduction

Download all three `evidence/bay-controls-*.tar.gz` archives and the manifest.
Verify every archive size and SHA-256, then extract all archives into one empty
directory. Python 3.11+ and NumPy are enough to recompute the scores; no network,
model forcing files, SciPy, native extension or new radar acquisition is used.

```python
import hashlib, json, pathlib, tarfile
evidence = pathlib.Path('tools/validation/bay_nearshore_current_contest/evidence')
output = pathlib.Path('bay-nearshore-public-reproduction')
output.mkdir(exist_ok=False)
manifest = json.loads((evidence / 'manifest.json').read_text())
for item in manifest['artifacts']:
    path = evidence / item['file']
    assert path.stat().st_size == item['bytes']
    assert hashlib.sha256(path.read_bytes()).hexdigest() == item['sha256']
    with tarfile.open(path) as archive:
        archive.extractall(output, filter='data')
```

```sh
python bay-nearshore-public-reproduction/reproduce.py bay-nearshore-public-reproduction tools/validation/bay_nearshore_current_contest/evidence/manifest.json reproduced.json
```

This verifies all 48 payload files, complete three-way Gate partitions, all
model/repeat masks, time-operator panels, source/specification identities and
published scalar outputs. It also redoes exact serialized Bay/coast containment
and per-region coverage from the retained source-coordinate/geometry subset.
The separate independent review checks direct error arithmetic and reconstructs
every paired model vector from the original frozen environmental archive.
Those original forcing bytes are not duplicated here; their hashes and paths
are in the plan and preparation receipt. The shared raw NCSS replies are
retained with `coastal_current_contest`, not reacquired or merged by this study.

## Reproduce the ownership figure

Use the extracted files and install NumPy and Matplotlib in your chosen analysis
environment. The delivered image used NumPy 2.5.5 and Matplotlib 3.11.2; a
different version may render different PNG bytes while preserving the data.

```sh
python bay-nearshore-public-reproduction/plot_ownership.py --geometry bay-nearshore-public-reproduction/geometry.npz --ownership bay-nearshore-public-reproduction/ownership.npz --coverage bay-nearshore-public-reproduction/coverage.json --output ownership.png
```

Colored dots are radar locations with at least one finite vector, not dye,
concentration or observations at every hour. Their owner comes from actual
serialized XY containment. Mesh outlines use original source-node lon/lat and
therefore approximate the rounded serialized boundary at sub-metre scale.
The star is an approximate Golden Gate landmark, not a new transport section.
There are no tiles or implied coastline truth in the figure.

## Rerun source sampling

`evaluate.py PLAN METHODS_ROOT NEW_OUTPUT` additionally requires the declared
immutable model series, geometry and restored radar archive at the plan's
paths, plus the frozen seven-file metric dependency tree in the public
`methods/` directory. Run `test_contract.py` first with `BAY_METHODS_ROOT`
pointing to that tree. Use the declared 2 CPU / 5 GiB / swap 0 research cap and
one numerical thread; never substitute current provider responses for this
frozen cohort. It checks all hashes before and after evaluation and keeps
coverage evidence before calculating scores.

Bay source top-level velocities were not retained, so the study reports no
Bay top-level panel. The primary 2m view and deliberately mismatched depth-mean
diagnostic share exact physical radar coordinates, original `bay_used` mapping
and common support. Raw means retained/remapped SFBOFS. WCOFS is never
extrapolated from the coastal mesh into the Gate. All original outcomes,
including regional harms and insufficient support, remain public.

## Source/operator supplement

The separate [compact supplement](evidence/source-operator/source-operator-supplement.tar.gz)
adds a retained-template extraction audit and a fixed one-hour native-face
versus coarse-operator diagnostic. It does not alter the original manifest or
score arrays. The archive contains 15 files, is 213,851 bytes, and has SHA-256
`03740491ad20c445e569e375a5993efd1ab152c93ab192c4694609a495d7fe19`.

After downloading the archive, verify that hash, extract into an empty
directory, verify the internal manifest and reproduce the support/arithmetic
checks with Python and NumPy:

```sh
sha256sum source-operator-supplement.tar.gz
mkdir bay-source-operator
tar -xzf source-operator-supplement.tar.gz -C bay-source-operator
python -c "import hashlib,json,pathlib; p=pathlib.Path('bay-source-operator'); m=json.loads((p/'source-operator-supplement-manifest.json').read_text()); assert all(hashlib.sha256((p/f).read_bytes()).hexdigest()==v['sha256'] and (p/f).stat().st_size==v['bytes'] for f,v in m.items()); print('All payload identities verified')"
python bay-source-operator/reproduce_remap.py bay-source-operator
```

This offline path checks all 420 location records and 144 summary scalars
without provider access. The full source probes require the original retained
56.6MB NetCDF template and matching mesh/cache specified by hash in the plan;
they are not duplicated in this compact package. The reports distinguish
that limitation from public arithmetic reproduction. Neither path claims
new observed-current skill or a validated dye plume.
