# The model runner: setting it up and updating it

The model runner is one Debian 13 container (on this project, CT 705
`fdmr-runner`) that fetches the data, runs the models and publishes each
cycle, and serves the viewer. Everything it needs is in this repository; this
page is the order to do it in. Commands run as the `fdmr` user unless marked
**root**. Its data lives under `/srv/fdmr-data` (`FDMR_DATA`), its code in
`~fdmr/fdmr` (a checkout of this repository), its Python in `~fdmr/venv`.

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

4. DSM2 (the Delta's model), built from DWR's public sources:
   `runner/dsm2/build_dsm2.sh` (see `runner/dsm2/README.md`). It needs Intel
   oneAPI 2023.2 and takes about an hour.

5. **root**: the schedule (systemd timers for the hourly, Delta and nightly
   cycles and the what-ifs' queue, the what-ifs' endpoint, and the development server on port 8090) and the viewer's web
   server (Caddy on port 8091):

   ```sh
   sh ~fdmr/fdmr/runner/schedule/install.sh
   sh ~fdmr/fdmr/runner/web/install.sh
   ```

6. The viewer, built and put live: `sh ~/fdmr/runner/update.sh`.

7. The public route: the site's edge proxy (on this project CT 703, shared
   with other sites) sends `/sturgeon/<region>/` to the runner's port 8091.
   Its Sturgeon lines are copied in `runner/web/edge-route.caddy`, for
   reference only: the edge's own file is the one in force.

## What runs

Three systemd timers run `runner/schedule/cycle.sh` as the `fdmr` user, for
each region in turn. A region's failure does not stop the next.

- **hourly**, at 20 past each hour except 00, 06, 12 and 18 UTC: fetch the
  gauges and forecasts, then publish.
- **delta**, at 20 past 00, 06, 12 and 18 UTC: the same, and for a region
  with DSM2 (`regions/<id>/dsm2.toml`) its DSM2 run (HYDRO, then QUAL's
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
  solver beside HYDRO, with QUAL on its flows (`fdmr_runner.shadow`, #120).
  HYDRO stays the published model. The shadow is stopped after 15 minutes
  (`timeout 900`) and never fails the cycle; a failure is recorded in the
  cycle's steps.
- **nightly**, at 08:05 UTC (00:05 Pacific Standard Time): the same as
  hourly, with the channel measurements and recalibration, then the nightly
  regime (`fdmr_runner.nightly`): a hindcast of the Delta and the rivers,
  the prediction ledger's scores, and the night's log. The Delta hindcast
  keeps GTM's sediment run, which the ledger scores (#40).

A cycle waits for the one before it on the cycle lock,
`/srv/fdmr-data/.cycle.lock`, for at most 25 minutes. Each step's time and
peak memory go into `store/cycle-steps-<region>.json`, and each mode's last
run into `publish/cycle-runs.json`, for check.html.

**Memory and disk.** The container's `/tmp` is in its memory (within its 8 GB),
so nothing large goes there. DSM2's temporary files are on disk, and trial
and experiment runs go in `/srv/fdmr-data/scratch`. Experiments take a lock of
their own, `/srv/fdmr-data/.experiment.lock`, and run at low CPU priority, so
a cycle never waits for one (#39).

## What-ifs (#130)

The owner's what-ifs, sent from the model editor, are taken by
`fdmr_runner.whatif serve` (`fdmr-whatif.service`, 127.0.0.1:8092, behind
Caddy's `/runner/`) and queued in `/srv/fdmr-data/whatif`;
`fdmr-whatif-work.timer` runs the oldest waiting one every 5 minutes, if no
cycle is running, under the experiments' lock, at low priority and inside
4.5 GB (`MemoryMax`). Each is published to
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

Breach sites are the region's `islands.toml`; a release can be changed on
any river reach that does not join another river reach (the Sacramento from
Keswick: its change is carried on into the Delta at Freeport).

## Every update

Change the code only between cycles, holding the cycle lock, so a running
cycle never imports a mix of old and new: `flock /srv/fdmr-data/.cycle.lock
git pull` in `~/fdmr`. Then `sh ~/fdmr/runner/update.sh`. It replaces the
Python binding under the same lock, then rebuilds the engine's WebAssembly and
the viewer, and puts the viewer live (`runner/web/deploy_app.sh`). It stops at
the first step that fails, before anything is put live. The cycles pick up the
new Python code on their next run. After a change to the schedule or the web
server, run their install script again as root.

Credentials (never in this repository): NASA Earthdata's token in
`~/.config/fdmr/earthdata-token`, OpenET's key and USGS's key where their
adapters say.
