# Installing and updating the model runner

## Hosted schedule

The hosted service schedules two forecast rounds per day, staggered across the nine regions. As of 31 December 2026 the rounds begin at 06:00 and 18:00 UTC. The full Bay–Delta runs are scheduled for 06:20 and 18:20 UTC. These are requested start times. The actual time a forecast becomes public determines when its evaluation begins.

The compute server handles available model, assembly and scoring jobs. The publishing host coordinates them, verifies returned files and serves each accepted forecast. A failed remote job can fall back to the publishing host before a new forecast has been issued. Check the active index and receipt before a retry. The maintenance job at 08:20 UTC runs calibration and historical checks separately without replacing the public forecast.

Score processing is scheduled for 07:10 and 19:10 UTC. Each pass uses a completed midnight or noon UTC cutoff and all eligible measurements in the window, including readings between cutoffs. The forecast for an earlier start remains fixed when a newer forecast replaces it on the map. The scorecard can follow it for up to 14 days where both predictions and observations exist. [Extra hourly targets](../python/fdmr_runner/issued_hours.py) stay separate from the published ledger and must agree on every overlap.

The hosted timers and worker dispatch are deployment settings. Check the active timers and receipts when investigating freshness. Legacy job names such as `hourly` describe a work plan. The hosted service can schedule that plan once per day alongside another round using the `nightly` plan. The repository installer below generates the single-host defaults. Running it alone will not reproduce the hosted schedule or provision the production worker.

## Single-host installation

One Debian 13 container can fetch the data, run the models, publish each cycle and serve the viewer. Commands run as the `fdmr` user unless marked **root**. The examples use `/srv/fdmr-data` (`FDMR_DATA`) for data, `~fdmr/fdmr` for the checkout and `~fdmr/venv` for Python.

For a separate Linux machine that runs frozen research jobs while this runner
keeps publishing live forecasts, use the [compute-worker setup](compute/README.md).

## Once: a new runner

1. **root**: the system packages: Python 3.13 with venv, a C toolchain, Node
   20 or later with npm, and curl.

   ```sh
   apt-get install -y python3 python3-venv python3-dev build-essential nodejs npm curl git
   adduser --disabled-password --gecos "" fdmr
   mkdir -p /srv/fdmr-data && chown fdmr:fdmr /srv/fdmr-data
   ```

2. Rust and wasm-pack, for the engine and its WebAssembly build:

   ```sh
   curl https://sh.rustup.rs -sSf | sh -s -- -y
   . ~/.cargo/env && rustup target add wasm32-unknown-unknown && cargo install wasm-pack --locked
   ```

3. The code and its Python environment. `python/` is installed with its test
   extras (pyproject.toml); `crates/fdmr-py`, the engine's Python binding, is
   built by maturin through pip:

   ```sh
   git clone https://github.com/TripoFisch/FischerDeltaModelReturns.git ~/fdmr
   python3 -m venv ~/venv
   ~/venv/bin/pip install './fdmr/python[test]' ./fdmr/crates/fdmr-py
   ```

4. Build DSM2 from DWR’s public sources for the Delta reference run and starting conditions. Use
   `runner/dsm2/build_dsm2.sh` (see `runner/dsm2/README.md`). It needs Intel
   oneAPI 2023.2 and takes about an hour.

5. **root**: the schedule (systemd timers for each region's own hourly, Delta
   and nightly cycles, generated from its `region.toml` `[schedule]`, and the what-ifs' queue, the what-ifs' endpoint, and the development server on port 8090) and the viewer's web
   server (Caddy on port 8091):

   ```sh
   sh ~fdmr/fdmr/runner/schedule/install.sh
   sh ~fdmr/fdmr/runner/web/install.sh
   ```

6. The viewer, built and put live from the checked-out main commit:
   `FDMR_DEPLOY_COMMIT=$(git -C ~/fdmr rev-parse HEAD) sh ~/fdmr/runner/update.sh`.

7. The public route: the site's edge proxy (on this project CT 703, shared
   with other sites) sends `/sturgeon/<region>/` to the runner's port 8091.
   Change public paths in the [website edge configuration](https://github.com/TripoFisch/tripofischwebpage/blob/main/deploy/web-edge.Caddyfile).
   The local `runner/web/edge-route.caddy` is a November snapshot.

## Default cycle plans

Staggered starts reduce contention for the shared cycle lock. A region's
`region.toml` `[schedule]` says when, in UTC, or in the region's own hours
with `local = true` (`fdmr_runner.schedule`);
`runner/schedule/install.sh` checks that no two regions start within 5
minutes of each other and writes one timer per region and kind,
`fdmr-cycle-<region>-<kind>.timer`, which runs `runner/schedule/cycle.sh
<kind>:<region>` as the `fdmr` user. `python -m fdmr_runner.schedule table
regions` prints the complete timetable. The [regional schedule and reach inventory](../docs/regions/README.md) is generated from these same files.
The nine public regions and the Colorado fixture all declare schedules.
The configured minute is the requested start time. Check the installed
timers and the publication age on the host to identify delays.

What a region's cycle runs is built from its reaches (#180):
`runner/schedule/cycle.sh` takes the lock and runs `fdmr_runner.cycle` for
each region, which finds each reach's driver (`fdmr_runner.drivers`, by the
reach's `kind` and its `flow_source`, or its `network`) and runs them in the
order the region's `[[handoffs]]` pass the water on, each given the
published output of the reach upstream it needs; among reaches the handoffs
leave unordered, the quicker first. A driver whose file beside region.toml
(`dsm2.toml`, `bay.toml`, ...) is missing is left out, said so in the log.
Each reach's work lives in `/srv/fdmr-data/<reach id>/<region>/` (the open
networks' in `network/<region>/`). `python -m fdmr_runner.cycle <kind>
~/fdmr/regions/<id> --plan` prints the steps a cycle would run now and runs
nothing. A new region whose reaches are of kinds and sources already driven
needs data files only; a new kind of reach or external model is one entry in
`fdmr_runner.drivers.DRIVERS`.

What each kind of cycle does (`full` was named `delta` before #180;
`cycle.sh delta` still runs it):

- **hourly**: fetch the
  gauges and forecasts, then, for a region whose `region.toml` names a
  `network` built from open data (the Rhine-Meuse's tidal branches, #152),
  our own solver on the store's readings (`fdmr_runner.network_run`, stopped
  after 10 minutes), then publish. Virtual gauges' storm inflow
  (`virtual_gauges.toml`, #116, #151) is worked out in the publish.
- **full**: the same, and every reach an external model's forecast drives.
  For a region with a DSM2 reach (`flow_source = "dsm2"`, `dsm2.toml`) its DSM2 run (HYDRO, then QUAL's
  salinity and temperature and GTM's sediment side by side), the export
  canals and NOAA's Bay forecast (`bay.toml`), then the coast past it,
  NOAA's West Coast forecast joined to the Bay (`coast.toml`, #113: about
  40 MB fetched a day, 1.5 minutes, 0.2 GB of memory; its archive grows by
  at most 64 output times a run). Its first year of archive, for the
  extension past 72 hours, is fetched once by hand, outside the cycle and
  newest first (0.63 MB an output time, 1.8 GB for the year; from 40 a
  minute down to 4.5 a minute from NCEI's archive, so one to ten hours; the
  fit starts once 28 days are in): `nice ~/venv/bin/python -m fdmr_runner.coast ~/fdmr/regions/<id>
  /srv/fdmr-data/coast/<id> --archive` (no `--publish`). Then the shadow: our own
  solver beside HYDRO, with our own EC transport on its water (`fdmr_runner.shadow`, #227).
  Before cutting Bay ownership, the cycle prepares the coastal grid with
  `fdmr_runner.coast --grid-only` and passes its validated `grid.npz` to
  `fdmr_runner.bay --coast-grid`. A source/window mismatch stops the Bay cut.
  Regional publication rejects incomplete or stale Bay/coast geometry pairs;
  the previous regional publication stays current if the new pair fails.
  HYDRO stays the published model: the reach's `flows = "external"` in
  region.toml (#180; before it `dsm2.toml`'s `flows = "hydro"`). Setting it
  to `"ours"` publishes our solver's flows from DWR's own inputs, through the
  DSM2 driver (#126), with HYDRO run over the first day only for the
  tidefile layout QUAL and GTM read; it is left off until Old and Middle
  River's split is fixed (#143). The shadow is stopped after 15 minutes
  (`timeout 900`) and never fails the cycle; a failure is recorded in the
  cycle's steps. With `[shadow] version` in `dsm2.toml`, the shadow also
  publishes its water and EC as that model version's Delta reach (#172, #227), into
  `/srv/fdmr-data/delta/<id>/versions/<version>/latest`; every publish then
  links each `versions/*/latest` in with `--version`, and the cycle carries
  the version in `versions/<version>/` beside the default (docs/format.md,
  "Model versions"). A version from an older run than the default's Delta is
  left out and reported in the cycle's problems. The solver includes the built
  carried rivers and date-appropriate flooded ground. Transport warms on
  HYDRO before the solver window, then transfers common-channel and pool salt
  mass by identity; added river water starts at the joining node's warmed EC,
  and initially wet ground at its bank nodes' mean EC. `shadow.json` records
  these added masses and the transport budgets. Published days cover only the
  overlap with our solver's window, with our own EC and salinity and each
  flooded cell as a pool. Sturgeon 2.1.5 also carries experimental channel
  temperature and suspended sediment where forcing and transport checks
  support them. Missing fields remain unavailable. Do not interpret flooded
  cell volume as a measured flood boundary or assume a channel average is
  a point reading. See [the release checks](../docs/release-2.1.5.md).
  A failed build leaves the previous `latest` intact. Check a 21-day replay
  for runtime and peak memory against the 15-minute limit, transport budgets,
  station EC and flooded geometry when changing this path.
- **nightly**: the same as
  hourly, with the channel measurements and recalibration; for a region with
  `exchange.toml`, the parcel runs at the Golden Gate on the Bay's published
  fields (`fdmr_runner.exchange`, #110: 85 s by hand on 30 Nov 2026), which
  the Bay's next publish carries; then the nightly regime
  (`fdmr_runner.nightly`): a hindcast of the Delta and the rivers, the
  prediction ledger's scores, each day's forecast of each later day and each
  station's hourly series for the validation page (`validation/forecasts.json`,
  `series.json`, #103, #146), the matched forecast contest
  (`validation/contest.json`), and the night's log. The Delta hindcast keeps
  GTM's sediment run, which the ledger scores (#40). For a region with
  `sea.toml` (#148), the sea off its coast from Copernicus Marine
  (`fdmr_runner.sea`): what is missing or a day old is fetched through
  Copernicus Marine's toolbox, run from its own venv (`FDMR_CMEMS`, default
  `/home/fdmr/venv-cmems/bin/copernicusmarine`) with the account's
  credentials it keeps itself (`copernicusmarine login`, once, as the fdmr
  user; never copied anywhere else), and published as the reach `sea`; every
  publish then carries the latest. Without the toolbox the step is left out.

In a single-host installation the regions share one cycle lock, `/srv/fdmr-data/.cycle.lock`: a
cycle that runs long makes the next wait its turn (for at most 25 minutes)
rather than run beside it. Each step's time and peak memory go into
`store/cycle-steps-<region>.json`, and each run's outcome into
`publish/cycle-runs.json`, keyed `<kind>:<region>`, for check.html.
`cycle.sh <kind>` on its own, by hand, runs every region with a `[schedule]`
in turn (`python -m fdmr_runner.schedule regions regions`), or those in
`FDMR_REGIONS`.

**Memory and disk.** The container's `/tmp` is in its memory (within its 12 GB),
so nothing large goes there. DSM2's temporary files are on disk, and trial
and experiment runs go in `/srv/fdmr-data/scratch`. Experiments take a lock of
their own, `/srv/fdmr-data/.experiment.lock`, and run at low CPU priority, so
a cycle never waits for one (#39).

### Matched forecast contest

The [river operations and own-solver validation report](../docs/quality/river-forecast-validation.md)
records the separate archived experiments. The operations benchmark uses actual
future upstream flow and withholds downstream targets; it is not an issued
forecast. The own-water assimilation comparison uses one verified archived
origin and leaves `[assimilation] use = false`. Both must run against immutable
scratch stores, under `/srv/fdmr-data/.experiment.lock`, without a long read
transaction on the live store. The HEFS experiment emits explicit nominal and
elapsed horizon readiness; incomplete source tails must not be held and labelled
as a complete probabilistic fourteen-day forecast.

The default nightly plan writes `publish/<region>/validation/contest.json` and logs its group
counts and exclusions. To reproduce an evaluation from a ledger and store
snapshot, use an explicit UTC cutoff in Unix seconds.

```sh
python -m fdmr_runner.contest LEDGER.sqlite STORE.sqlite contest.json --now UTC_SECONDS --window-days 30
```

Each group identifies a station series, scored quantity, model kind, code,
region and calibration fingerprints, and lead band. The report gives the
actual nominal and elapsed lead ranges and counts of distinct observation
timestamps, issue cycles, issue days and target days. The `leads` rows follow
`lead_columns` and show which exact nominal leads have results. Repeated
forecasts of one reading count as multiple pairs and one observation. These
counts describe sample coverage. Hydrologic independence requires event-level
analysis.

A prospective row requires a live target and its nearest finite observation
to both fall strictly after a successful activation receipt. The receipt is
written after the `current` link swaps and is bound to that build's unique
token; ledger insertion alone does not establish publication. Old archives
without receipts remain `publication_unverified`. Observations must be
within 30 minutes of the target and timestamped through the scoring cutoff.
Live rows at or before activation and rerun hindcasts have distinct retrospective
groups. Each comparator scores the model on its own shared rows. The joint
source and persistence row uses only targets both can score. Source values
come from the published field archived in the ledger, stopping at the native
source horizon: held extensions and interpolation beyond the final native
sample do not count as raw forecasts. Reach source, native horizon and model
settings are preserved in cycle provenance. Cross-variant scores require
the same nominal issue, target, physical check and matched observation after
both publications. Exact overlap is reported even when it is empty. When an
alternate is retained, its actual default counterpart is retained at the same
issue, so independently started recording schedules cannot stay disjoint.
Existing published predictions remain immutable. Observation conversions
have separate point identities when their calibration changes.
The first issue after a code, region or calibration fingerprint changes is
retained even inside the usual six-hour sampling interval, so a new version's
first hours are not absent from the contest.

Persistence uses the most recent reading through the nominal issue, up to
six hours old. Eligible tidal quantities also have a fit of M2, S2, K1 and O1
over up to 30 days leading into the issue. A second tidal comparator holds
the residual at the latest reading up to six hours old. This reading is held
out of the harmonic fit. Baselines use the earlier recording time if it
precedes the nominal issue. New live issues freeze the persistence value,
harmonic coefficients, frequencies and residual before publication, along
with a compressed, hashed history containing measurement and fetch times.
Measurement timestamps cannot exceed that origin; fetch times cannot exceed
capture. A delayed publication may capture data after its nominal issue, so
both times remain explicit. Failed attempts retain their own snapshots;
published snapshots are immutable.

Verification uses the latest stored observations. Older issues without a
baseline snapshot remain `reconstructed_revised_history`; they cannot be
backfilled into an as-issued claim. Captured and reconstructed competitors
are scored in separate groups. Invalid snapshots exclude those competitors
without replacing them with revised history. `horizon_readiness` reports
actual elapsed day-1 through day-14 support, captured snapshots, usable
captured competitors, and pairs reaching a full 336 hours after publication.
These are coverage counts, not independent-event counts or a skill claim.

The [December 4 comparisons](../tools/validation/matched_contest/README.md)
retain station, version and comparator masks across all three regions. HF
radar refreshes also retain a `.status.json` request/result receipt beside
the cache: a failed refresh preserves the old data and its age but still
fails the current comparison. Published successful checks include observation
provenance. Surface radar and depth-averaged current scores remain distinct
from an identical-layer validation.

## What-ifs (#130)

The owner's what-ifs, sent from the model editor, are taken by
`fdmr_runner.whatif serve` (`fdmr-whatif.service`, 127.0.0.1:8092, behind
Caddy's `/runner/`) and queued in `/srv/fdmr-data/whatif`;
`fdmr-whatif-work.timer` runs the oldest waiting one every 5 minutes, if no
cycle is running, under the experiments' lock, at low priority and inside
6.2 GB (`MemoryMax`, with `MemoryHigh` 5.5 GB). Each is published to
`/srv/fdmr-data/publish/<region>/whatif/<id>/`, which the viewer opens at
`?whatif=<id>`. `~/venv/bin/python -m fdmr_runner.whatif list` shows the jobs.

**The owner's key**, once (and again to replace it), as the `fdmr` user:

```sh
cd ~/fdmr/python && FDMR_DATA=/srv/fdmr-data ~/venv/bin/python -m fdmr_runner.whatif new-key
```

It prints a new key once and writes only its SHA-256 to
`~/.config/fdmr/whatif-key.sha256` (mode 600); the key itself is kept
nowhere on the runner and never in this repository. Enter it in the model
editor's "Owner's key"; it stays in that browser's localStorage. Until a key
is set, every request is refused (403). The service reads the hash on every
request, so a new key works at once.

Breach sites are the region's `islands.toml` (Jones Tract, as DWR ran its
2004 flood, and the islands added in #157) and, for a river's levee, its
`river_breaches.toml` (#159, a rough guide). A release can be changed on any
river reach with a release gauge: a reach that joins another river carries
its change on into it (#159), so the American's, the Feather's and the
Yuba's reach the Sacramento and the Delta at Freeport. The newest ten
what-ifs are kept per region.

**The visitors' menu and spare-time runs (#159).** The region's
`whatif_menu.toml` lists ready-made what-ifs, served at
`/runner/whatif/menu/<region>` and shown in the viewer's "What-ifs" group.
One run per item per 6-hourly period, shared by whoever asks. Visitors cannot
start one while `visitors_may_ask` is false (the owner's #131 decision); the
owner's key can. With nothing waiting, the worker runs the next item in
spare time once the host has been quiet (under a quarter of its processors
in use for 30 minutes, `[spare]`): each 5-minute turn samples `/proc/stat`
into `/srv/fdmr-data/whatif/load.json`. Inside CT 705, check once that this
is the whole host's use and not only the container's:

```sh
cd ~/fdmr/python && FDMR_DATA=/srv/fdmr-data ~/venv/bin/python -m fdmr_runner.whatif quiet
```

and compare its share with the host's own (`top` on the Proxmox host at the
same moment). If it reads only the container, the spare-time runs start
whenever the container is quiet; set `[spare] enabled = false` until a host
reading is wired in.

## The what-ifs' emulator (#193)

The editor's "Quick look" answers a what-if in seconds with an emulator of
the Delta's salinity (`fdmr_runner.emulator`, `regions/<id>/emulator.toml`),
trained only on the model's own DSM2 runs: the live and hindcast runs kept
in `/srv/fdmr-data/delta/<id>/runs` and `/srv/fdmr-data/hindcast/<id>/delta/runs`,
and the experiments' run folders. It is served by the what-ifs' endpoint
(`POST /runner/whatif/quick/<region>`, the owner's key), which reads the
newest Delta run once (a few tens of seconds) and keeps its daily forcing in
`/srv/fdmr-data/emulator/<id>/baselines/`. Nothing is queued or run.

Training is by hand, as a job: three steps, one after another, each at the
lowest priority, single-threaded and capped. The build reads the run
folders' tidefiles and QUAL output a block at a time; training and the
hold-out check fit six numbers per station by least squares. On the first
training (8 runs, 2360 days) the build took 22 s with a memory peak of
1.1 GB as systemd counts it, page cache included (7.5 s of CPU: it waits
on the disk), training 8 s and the hold-out check 34 s, each under 50 MB.
A run folder that has gone (a cycle prunes its runs) is left out and said
so. As **root** inside the runner:

```sh
J="--uid=fdmr --gid=fdmr --nice=19 -p MemoryMax=1500M -p MemoryHigh=1200M -p CPUWeight=10 -p IOWeight=10
   --setenv=FDMR_DATA=/srv/fdmr-data --setenv=OMP_NUM_THREADS=1 --setenv=OPENBLAS_NUM_THREADS=1
   --working-directory=/home/fdmr/fdmr/python"
E="/home/fdmr/venv/bin/python -m fdmr_runner.emulator"
R=/home/fdmr/fdmr/regions/sf-bay-delta
O=/srv/fdmr-data/emulator/sf-bay-delta
systemd-run --wait --unit=fdmr-emulator-build -p RuntimeMaxSec=7200 $J /bin/sh -c "$E build $R $O \
  /srv/fdmr-data/delta/sf-bay-delta/runs/* /srv/fdmr-data/hindcast/sf-bay-delta/delta/runs/* \
  /srv/fdmr-data/scratch/exp44/false-river-barrier-2015 /srv/fdmr-data/scratch/exp44/false-river-barrier-2021 \
  /srv/fdmr-data/scratch/exp44/suisun-gates-2018 /srv/fdmr-data/scratch/exp44/suisun-gates-2023"
systemd-run --wait --unit=fdmr-emulator-train -p RuntimeMaxSec=3600 $J $E train $R $O
systemd-run --wait --unit=fdmr-emulator-evaluate -p RuntimeMaxSec=3600 $J $E evaluate $R $O \
  --publish /srv/fdmr-data/publish/sf-bay-delta/validation
journalctl -u fdmr-emulator-build -u fdmr-emulator-train -u fdmr-emulator-evaluate --no-pager | tail -60
```

The build prints each run's days and hold-out group (the year of its middle
day: 2015, 2018, 2021, 2023 and 2026 here); `training.json`, `model.json`
and `skill.json` are written to the emulator's folder, and the skill to the
validation page (`validation/emulator.json`). The quick look answers no
station until `skill.json` exists. Train again when the archive has grown
(more experiments, or our own solver's runs once it is the backbone, #179).
A build keeps the runs already in `training.json`, including their daily
inputs, EC and hold-out groups, even after their source folders are pruned
or omitted from the command. It prints each saved run it keeps. A successfully
reread run replaces the saved run with the same name (the folder's basename),
with its group assigned by `--group` or its middle year's default. A failed
read is reported and leaves the saved run intact.

To remove a run explicitly, use `build REGION OUT --drop NAME`; repeat
`--drop NAME` for more runs. Names match exactly, and a dropped run is excluded
even if its folder is supplied in that build. No run folders are needed for
a drop-only build. A later build can add the run again if its folder is supplied.
Run `train` and `evaluate` afterwards to update the model and skill.
To restore a saved archive, copy it to `OUT/training.json` before building;
the first training's backup is `/srv/fdmr-data/emulator/keep/training-2026-12-02.json`
(#225). Additional wet and dry years still need new model runs.

### What the first training found (1 Dec 2026)

Eight runs: the four experiment years (`scratch/exp44`: False River barrier
2015 and 2021, Suisun gates 2018 and 2023, 549 or 365 days each) and four
2026 runs (two live, two hindcast, 133 days each from late July or early
August). Each year was held out in turn; scored against the full model's
daily EC after the spin-up, typical days (inside the training's 5-95%
range) apart from the extremes.

- **X2** is close: RMSE 1.27 km on typical days (bias +0.04 km, the
  largest miss 5.1 km), 1.12 km on the extremes (largest 7.2 km).
- **The western Delta and the Sacramento side follow the model**:
  Nash-Sutcliffe efficiency on typical days 0.98 at Port Chicago, 0.95 at
  Mallard, 0.93 at Collinsville, 0.85 at Emmaton, 0.82 at Antioch, 0.63 at
  Rio Vista; Mossdale (on the San Joaquin, the south river's water) 0.70;
  Jersey Point 0.59 and False River 0.57.
- **The interior and south Delta do not**: Dutch Slough 0.46, Holland Cut
  0.36, Old River at Bacon Island 0.28, near Tracy 0.25, at Highway 4
  0.21, Rough and Ready Island 0.13, Middle River 0.12, Victoria Canal
  0.11, Turner Cut -0.01. Their fits sit on the bounds of the form (shape
  exponent p at its floor 0.1 at Old River near Tracy, Turner Cut, Rough
  and Ready and Mossdale; the antecedent flow's beta at its ceiling 1e5 at
  Middle River, Victoria Canal, Old River near Tracy, Turner Cut and Rough
  and Ready): the antecedent outflow carries almost nothing there, and the
  exports' pull is fitted as zero at most of them. Their salt comes from
  the San Joaquin, the islands' drainage and the export pumps' draw, which
  an outflow-driven sea-salt law does not hold (#224).
- **The newest year is the hardest**: held out, 2026 (trained on the four
  experiment years only) has Port Chicago at 0.84 with a bias of -580
  uS/cm, and Jersey Point and False River near 0.2. Held out, the wet 2023
  had 129 days beyond the others' 30-day outflow; the archive has few wet
  or very dry years.

So the quick look answers only the stations at or above `min_nse`
(emulator.toml, 0.5): that leaves the interior and south Delta to the full
run, and says so. A station the form cannot follow also hardly moves
when a what-if changes the flows, and a "no change" there would read as an
answer. X2 with the what-if is placed only when all of X2's stations pass.

A trial quick look by hand, without the endpoint:

```sh
echo '{"changes": [{"flow": "north", "add_m3s": 200, "from": "2026-12-03T00:00Z"}]}' > /tmp/w.json
cd ~/fdmr/python && FDMR_DATA=/srv/fdmr-data nice ~/venv/bin/python -m fdmr_runner.emulator predict \
  ~/fdmr/regions/sf-bay-delta /srv/fdmr-data/emulator/sf-bay-delta /tmp/w.json --runs /srv/fdmr-data/delta/sf-bay-delta/runs
```

## Every update

**Every deployed commit must already be in `main`.** Land and test the exact
commit first. Set `FDMR_DEPLOY_COMMIT` to its full lowercase 40-character SHA;
branch names, a patch-equivalent squash head, and `.deployed` are not identity
proof. An ancestor of current main is allowed for a deliberate rollback.
Active work may use branches. Merge completed work into main, then delete its
completed branch after checking that no unique work remains. Keep experiment
branches only while the experiments are active; their evidence remains in main.

Change the code only between cycles, holding `/srv/fdmr-data/.cycle.lock`, so a
running cycle never imports a mix of old and new. Stage a clean checkout or
`git archive` of that exact commit through the official deployment workflow.
Do not overlay modified tracked files. For example, after staging:

```sh
export FDMR_DEPLOY_COMMIT=FULL_COMMIT_ALREADY_IN_MAIN
sh ~/fdmr/runner/update.sh
```

`runner/require_main.py` first reads public GitHub main, pins its SHA, verifies
exact commit ancestry, and checks every tracked local file against that
commit's Git blob hashes (including executable modes and symlinks). It uses
three metadata requests when the recursive listing fits. If GitHub truncates
that listing, the guard discards it and reads the direct children, then each
subtree by its pinned SHA. Tree retrieval is bounded to 48 requests and
300,000 entries. A read-only token is optional. No file downloads are needed.
Missing, changed or off-main source, incomplete listings and network failures
stop the update before installation. Extra files outside explicit
build/cache locations are rejected, including untracked Python modules and
`ui/public` assets. The allowlist covers the virtual environment, Cargo target
and generated lockfile, UI dependencies/dist/WASM package, Python build metadata
and caches; it does not allow arbitrary untracked source. `.deployed`, when written by the release workflow, remains
a receipt only. Keep the JSON guard output in the deployment log.

The update holds the cycle/source-staging lock from its first identity check
through the completed build and viewer publication. A Linux staging wrapper may
hold that lock through inherited file descriptor 9 while swapping a clean
archive into place: the update reuses FD 9 only when `/proc/self/fd/9` names the
same inode, and still calls `flock` on it. Otherwise it opens its own lock.
If installation succeeded before a later build failure, rollback must restore
both the old source and its native/Python installation while retaining the lock;
restoring source alone does not restore the compiled binding. The app symlink
is unchanged until the final publication step.
The official staging wrapper can retain the lock without nested-lock deadlock:

```sh
(
    exec 9>/srv/fdmr-data/.cycle.lock
    flock -w 3000 9
    # Official workflow activates its verified clean archive and retains rollback here.
    FDMR_DEPLOY_COMMIT=FULL_COMMIT_ALREADY_IN_MAIN sh ~/fdmr/runner/update.sh
)
```

It reinstalls the
project's own Python packages and the binding under the same lock (so a
package added since the first install is importable everywhere), then
rebuilds the engine's WebAssembly and
the viewer. Under the same lock, `runner/web/activate_viewer.py` verifies the
entire source again after the build and writes a SHA-256 manifest for that
commit. It checks every staged file before switching the current link and
verifies the live copy against that same manifest. A failed live check restores
the previous link. For a standalone redeploy, `runner/web/deploy_app.sh`
requires an existing manifest and verifies both source and build under the lock.
After the live copy passes, `runner/web/retire_viewers.py` retires other
timestamped viewer builds with release manifests. Run it only under the
deployment lock. Keep no permanent runner rollback. For a staged switch,
verify the live site first, then remove the superseded code and release
staging files. Never prune model data, observations, issued cycles or
configuration. Tagged source and packages remain on GitHub.
It stops at the first failure; a later UI build failure does not undo an already
installed Python/native update. The cycles pick up the
new Python code on their next run. After a change to the schedule or the web
server, run their install script again as root.

Notebook publication uses the full guarded update above, followed by the
official website release workflow's `runner/web/deploy_notebook.py edge`
with `--source-commit FULL_COMMIT_ALREADY_IN_MAIN`. The old notebook-only
`app` role is disabled: cloning a viewer could copy unproven code and invalidate
its build manifest. Keep `runner/require_main.py` alongside the edge helper in
the repository's directory layout when staging them. Before creating
a release or changing any live link, the edge role checks ancestry and verifies that
the notebook manifest is the exact tracked
`ui/public/lab-notebook/manifest.json` blob at that commit; its existing SHA-256
file manifest binds every page and evidence asset. The receipt includes the
source commit and pinned main. This does not change website routing or replace
the official release workflow.

Credentials (never in this repository): NASA Earthdata's token in
`~/.config/fdmr/earthdata-token`, OpenET's key and USGS's key where their
adapters say, and the hash of the owner's what-if key (above).

**Built off-cycle, by hand** (tools/README.md): the seabed's tiles and the
charts (#107, #108), whose large files go beside the basemap in
`/srv/fdmr-data/basemap/`; the shore types (`tools/esi_shoreline.py`), the
virtual gauges' catchments (`tools/catchments.py`) and the Delta's land units
(`tools/land_units.py`), which go into region data.

Basemap replacements use the [coverage and activation workflow](../docs/basemap.md):
`fdmr_runner.basemap` requires `--geometry`, stages a verified archive and source
manifest, and `runner/web/deploy_basemap.py` activates it only from exact main
source after checking current geometry. The previous archive is retained.
