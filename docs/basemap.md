# Basemap coverage and activation

The basemap is a display asset. Its bounds must include **all published geographic
geometry**, including coastal mesh vertices and pool outlines, with at least 5 km
of context on every side. Bounds come from `regions/<region>/region.toml`; changing
them does not change the simulated domain. The coverage check uses spherical
degree distances and the most poleward model latitude for longitude clearance.

The December 2026 coverage repair uses these west/south/east/north bounds:

| Region | Basemap bounds | Reason |
| --- | --- | --- |
| Columbia | `[-124.40, 44.80, -121.85, 46.45]` | Include the modeled Willamette near Salem, south of the former 45.30° edge. |
| Rhine-Meuse | `[3.15, 50.65, 6.35, 52.75]` | Add context west of the published coastal mesh at 3.30303°. |
| SF Bay Delta | `[-124.35, 36.65, -120.25, 40.98]` | Include the full published coastal mesh, which extends beyond the nominal crop. |

## Stage and verify

Use the official [PMTiles CLI](https://docs.protomaps.com/pmtiles/cli) and the
runner's Python environment. `extract` retrieves the selected bounding box and
zooms; `verify` and `show --header-json` check the resulting archive. No zoom
increase is part of this repair: all three remain at levels 0–15.

```sh
PYTHONPATH=python python -m fdmr_runner.basemap regions/columbia /staging/new-maps \
  --geometry /srv/fdmr-data/publish/columbia/current/geometry --check-only

PYTHONPATH=python python -m fdmr_runner.basemap regions/columbia /staging/new-maps \
  --geometry /frozen-published-geometry/columbia \
  --source https://build.protomaps.com/20261205.pmtiles \
  --pmtiles /home/fdmr/bin/pmtiles --download-threads 2
```

The first command writes nothing and uses no network. A failed coverage check
stops before extraction. The second writes `<region>.pmtiles` and
`<region>.basemap.json` into a new staging location; existing files are refused.
The manifest retains the source URL, source/configuration SHA256 hashes, archive
hash and size, exact header, and per-file geometry coverage evidence. Keep failed
temporary files and logs when diagnosing an interrupted extraction; retry in a
fresh staging location. Use a capped research service for large downloads.

## Activate only after merging the source into main

Copy both staged files to a separate location on the runner, preserving their
bytes. Run the command from an exact release source tree, with its full commit:

```sh
python runner/web/deploy_basemap.py --root /exact/release/source \
  --commit FULL_MAIN_COMMIT --staged /staging/new-maps --region columbia \
  --geometry /srv/fdmr-data/publish/columbia/current/geometry --check-only

python runner/web/deploy_basemap.py --root /exact/release/source \
  --commit FULL_MAIN_COMMIT --staged /staging/new-maps --region columbia \
  --geometry /srv/fdmr-data/publish/columbia/current/geometry
```

The default destination is `/srv/fdmr-data/basemap`. Activation verifies exact
source bytes and main ancestry with `runner/require_main.py`, matches the staged
region, bounds, maximum zoom, generator source and archive hashes, rechecks the **current** published
geometry, and runs PMTiles verification. A per-region lock excludes concurrent
writers. The archive is copied and rehashed on the destination filesystem before
one atomic replacement; the old archive is retained by hard link under
`previous/`. No model cycle, service restart or viewer rebuild is involved.

A `prepared.json` record means only that the swap was prepared. A separate
`activation.json` records successful replacement. If a filesystem failure occurs
between replacement and the final receipt, reconcile the live archive hash with
the prepared record before retrying. Preserve previous assets and receipts for
explicit rollback review; never restore an older box without checking current
model coverage. Verify served range requests and representative tiles after
activation, then inspect the viewer around Salem and each coastal edge.

Unrelated region settings may change after extraction. Activation retains the
original build configuration hash and records the active main configuration hash
separately; it still requires an exact match of the effective basemap recipe and
generator source. The original build manifest is never rewritten for this case.

## Invalidate cached archives when replacing the same filenames

Basemap responses have a 24-hour cache lifetime. The viewer therefore adds one
stable revision query to each PMTiles URL, shared by dark and light styles:
`?v=coverage-20261206-1` for this coverage release. The token is
`BASEMAP_REVISION` in `ui/src/ui/basemap.ts`; it does not vary with frames, time,
or style changes.

Whenever a same-name archive is replaced, update that token in the reviewed
viewer source. Activate **all replacement archives first**, then switch to the
viewer containing the new token. Releasing the viewer first could cache the old
archive under its new URL. Existing open viewers retain their old URL until
reloaded; this change does not invalidate archives already held by those tabs.
