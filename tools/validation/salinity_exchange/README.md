# Exact channel/land exchange comparison

`plan.json` freezes four serial branches and four previously examined event
windows before scoring. The isolated baseline code is commit `ad62864`; the
current legacy branch must reproduce its trajectories and final inventories
exactly. The corrected branch uses integrated signed transfers at each actual
port. Prescribed drainage supplies context, not an isolated correction contrast.

```sh
python tools/validation/salinity_exchange/run.py \
  --frozen /srv/fdmr-compute/salinity/frozen-20261204 \
  --baseline-code /path/to/baseline \
  --land-region /path/to/current/regions/sf-bay-delta \
  --out /path/to/results
python tools/validation/salinity_exchange/score.py --out /path/to/results
```

Use the normal native-module runtime in `PYTHONPATH`. The frozen archive lacks
`land_units.json`, so the separately declared land directory is required; its
two expected input hashes are checked. `--prepare-only` verifies inputs/support
and writes the immutable declaration without running transport. The runner
hashes imported model packages, native module, input/config/DSS files, gauge
database, plan and itself. Replays stop if those change. A resumed branch uses
its own hashed seven-day pickle/NPZ checkpoints; never load untrusted pickles.
Completed branch reuse requires the full signature and artifact hashes.

Keep one CPU and 8 GiB, with a first 60-minute cap; rerun the same command to
resume. Progress reports each completed week. `score.py` can be staged later:
its declared metrics were already fixed in the plan and its own hash appears
in the scored receipt. `gates.json` retains parity and ledger failures and
blocks score interpretation if any required physical or provenance gate fails.

`matched.npz` archives timestamps, every model, observed EC and exact shared
case masks. `results.json` reports all stations/days, missing support, quarter
hour errors and matched daily means. Only nonnegative finite measurements
are retained. Approval-status qualifiers are counted, not misrepresented as
complete quality screening. The raw missing-source audit means a prescribed
series is absent; the scorer labels its **actual treatment per branch** because
the corrected store supplies EC to modeled positive diversion/seepage returns.

These are conditional EC transport replays on archived DSM2 HYDRO with old
geometry and fixed soil water, not new hydraulic, flood or as-issued forecast
validation. No own salt sources, assimilation or coefficient tuning is used.
Finite warmup from August does not establish equilibrated soil chemistry.
Inventories are EC times water volume, never kilograms of salt.
