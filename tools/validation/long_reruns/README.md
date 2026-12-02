# The long reruns: years, not weeks (#132)

DWR's DSM2, HYDRO and QUAL, on DWR's historical inputs, a water year at a time, scored against the Delta's gauges in the standard measures. The live checks cover the last 14 to 30 days; these cover ten years: every water-year class in both valleys, three floods, two droughts' summers and about 245 spring-neap cycles. Recorded and scored, never tuned to.

## What is run, and why those years

`plan.toml` holds the years, events and stations, with the reasons. In short:

- **Water years 2015 to 2024**, on DWR's 2026 input set (ref:dwr2026dsm2input), the set the live run uses. By DWR's classes (ref:dwr_wsihist, Sacramento/San Joaquin):
  - 2015 C/C
  - 2016 BN/D
  - 2017 W/W
  - 2018 BN/BN
  - 2019 W/W
  - 2020 D/D
  - 2021 C/C
  - 2022 C/C
  - 2023 W/W
  - 2024 AN/AN

  That is every class there is. The set's Mokelumne and Cosumnes inflows begin in December 2013, and its documented period in September 2014. So 2015 is scored from 1 January, after 120 days of spin-up from September 2014, as the survey check's historical run did (`../survey_wq/README.md`). It ran 2015 to 2024 whole.
- **Events**, each on its own days:
  - the floods of January-February 2017, February-March 2019 and January-March 2023;
  - June to September of 2015, 2021 and 2022, the critical years' summers, with the West False River barrier in 2015 and 2021-22.
- **Earlier years**: 2008 C/C, 2011 W/W (inside DSM2 v8.2's flow calibration) and 2014 C/C, on DWR's 2023.01 set (dsm2.toml `older_inputs`). They are skipped, with the reason, until that set is on the runner. More can be added to `plan.toml` (2007 D/C, 2009 D/BN, 2010 BN/AN, 2012 BN/D, 2013 D/C).
- **Stations**: flow at 12 gauges (USGS's tidal gauges and CDEC's), stage at 11 and EC at 23 (CDEC), each at the place the live cycle reads it (dsm2.toml). They are read by DWR's own output name (DSS), or by the channel's two ends drawn at the station's distance along it.
- **Temperature**: none. DWR's historical study runs QUAL for EC only, and its temperature study needs a weather file DWR's release leaves out (#205).

## What is scored

`score.py`, for each station and water year, the model's 15-minute series against the gauge's:

- **`measures.compare`**: the standard measures raw and, apart, tidally filtered (Godin's filter); the timing (the lag of best cross-correlation); and, for flow and stage, the tidal phase. That is each constituent's amplitude ratio and phase error, M2, S2, N2, K1 and O1, by harmonic fit over the year.
- **The spring-neap cycle**: each day's tidal range, modelled against measured.
- **Daily means** (filtered), with skill against the gauge's own **climatology**: each calendar day's mean over the plan's other years, a week either side, with the scored year left out.
- **Each event** on its own days, and every year's pairs **pooled** per station, and the medians **by water-year class**.
- **Stage**: each series' own mean over the year is taken off, because the gauges' datums differ. The mean difference is kept (`datum_offset_m`), not scored.

The results go to `results.json`. `tools/validation_doc.py` reads it into `docs/validation/sf-bay-delta.md` (check `bd-long-reruns`).

## The tools

- `rerun.py`, on the runner: DSM2, a chunk (a water year) at a time. It keeps each station's 15-minute series (`OUT/<chunk>/series.npz`) and the run's record (`run.json`, written last).
  - **Resumable**: a chunk with a `run.json` is not run again unless `--rerun`.
  - **Chunked**: `--only` names chunks, and `--max-hours` starts no new chunk after that long.
  - **Failures**: a chunk that fails is logged, its run folder is kept, and the next one runs.
  - **Locking**: it takes the experiments' lock and nices itself, as the experiments do, so the cycles come first.
- `observed.py`, anywhere: the gauges' record for every chunk, through the runner's own USGS and CDEC adapters, into a store of its own (an SQLite file). It is resumable too (`fetched.json`).
- `score.py`, anywhere with `fdmr_py` built: `OUT` and the observed store → `results.json`.

Built and tested locally (`python/tests/test_long_reruns.py`: the plan, the bookkeeping, the HDF5 reading and the scoring, on made-up series). The gauges' record for every chunk is fetched with `observed.py` on the development machine (1 Dec 2026; every chunk); it stays outside the repository.

## Runner commands

Run these one after another, never together, as `fdmr`, under `systemd-run` with the host's limits. Run each from a clone of this branch: the live tree's installed code is not the branch's. There are no Rust changes, so the runner's installed `fdmr_py` is enough. `rerun.py` takes `/srv/fdmr-data/.experiment.lock` itself, so do not wrap it in `flock` on that lock.

### 0. The branch (a minute)

```sh
cd /tmp && rm -rf fdmr-132 && git clone -q --branch claude/reruns-132 --depth 1 \
    https://github.com/TripoFisch/FischerDeltaModelReturns.git fdmr-132
mkdir -p /srv/fdmr-data/scratch/reruns132
```

### 1. Water years 2015 to 2019 (about 50 minutes; at most 3 hours)

```sh
systemd-run --unit=fdmr-reruns132-a --uid=fdmr --gid=fdmr -p MemoryMax=4500M -p AllowedCPUs=12-19 -p Nice=10 \
  --setenv=PYTHONPATH=/tmp/fdmr-132/python --working-directory=/tmp/fdmr-132/python \
  /bin/sh -c "/home/fdmr/venv/bin/python ../tools/validation/long_reruns/rerun.py ../regions/sf-bay-delta \
    /srv/fdmr-data/scratch/reruns132/work /srv/fdmr-data/scratch/reruns132/out \
    --only wy2015,wy2016,wy2017,wy2018,wy2019 --max-hours 3 > /srv/fdmr-data/scratch/reruns132/a.log 2>&1"
```

### 2. Water years 2020 to 2024 (about 50 minutes; at most 3 hours)

The same, with `--unit=fdmr-reruns132-b`, `--only wy2020,wy2021,wy2022,wy2023,wy2024` and `b.log`.

If a job stops or is stopped, run it again: chunks done are skipped.

**Estimates.** Each chunk is one HYDRO and one QUAL run over about 16 months: 120 days of spin-up and the water year. The survey check's historical run did the same windows on the runner in 516-571 s each (1 Dec 2026), and that included writing every day's fields. Reading 46 stations here takes a minute or two. So allow 9-11 minutes a chunk, about 50 minutes for five.
- **Memory:** HYDRO and QUAL each stay well under 1.5 GB, as the experiments' runs do. The station reading holds about 30 MB.
- **Disk:** while a chunk runs, its DSM2 run folder takes a few GB (the 5-minute tidefile), deleted after unless `--keep-runs`. Each chunk keeps about 5 MB (`series.npz`, `run.json`): 50 MB for the ten.
- **CPU:** one core at a time (HYDRO, then QUAL).

### 3. Back to the session

```sh
ssh webserver "pct exec 705 -- tar -C /srv/fdmr-data/scratch/reruns132 -czf - out a.log b.log" \
  > C:/Users/Gavin/Documents/fischer/notes/132-reruns/reruns132.tgz
```

Then, where `observed.py`'s store is (or anywhere, after running it):

```sh
python tools/validation/long_reruns/observed.py OBSERVED.sqlite            # resumable; 1-2 hours of fetching the first time
python tools/validation/long_reruns/score.py OUT OBSERVED.sqlite --json tools/validation/long_reruns/results.json
python tools/validation_doc.py && python tools/review_data.py
```

`score.py` takes a few minutes. It and `observed.py` can also run on the runner, with the same `systemd-run` limits: network and one core, under 1 GB, and the store takes about 1 GB of disk for every chunk's gauges.

### Later: DWR's older set

Once `inputs/dsm2-2023.01-historical` is installed (`../history/README.md`, step 0), the same command with `--only wy2008,wy2011,wy2014` runs the earlier years. That set has its own grid: check `run.json`'s `stations_missing` for any channel that is numbered differently there.

Before the gauges' continuous record, two sources are scoring targets for later years (listed on #132, 2 Dec 2026; not yet in `references.toml` or the plan):
- the Division of Water Resources' Bulletin 27 (1931), Table 9: Collinsville's salinity, 1920-29. Each value is a tidal cycle's mean, estimated from samples taken after high tide, so score it as an estimate, not as point samples;
- Enright and Culberson (2009, San Francisco Estuary and Watershed Science 7(2), Fig. 3): monthly EC from 1920-71. They were made from grab samples taken 1.5 hours after higher-high water every four days, and turned into conductance by regression on the 1966-71 overlap with the continuous recorders.

No DSM2 input set reaches those years. They would be forced as `../history/` forces 1977.

## Climatology for the live forecasts (#132)

The ledger now scores each forecast against climatology as well as persistence (`fdmr_runner.ledger.climatology`; `skill_vs_climatology` in the snapshot's `lead_days`). This needs at least three years of a check point's record in the runner's store, read from before the scored window. The store holds only what the cycles have fetched since November 2026, so `tools/validation/backfill_history.py` fills it: up to 15 years of each ledger point's daily values, from USGS (daily means) and CDEC (daily, or hourly where there is no daily sensor). It writes into the live store in the adapters' small batches, so a cycle beside it is not held up. It is resumable (`DONE.json`). Points from NOAA, or scored through a relation, are left out, and it says which.

### 4. The backfill (network; about 1 hour; about 0.3-0.5 GB more store)

First look at what it would fetch, then run it:

```sh
systemd-run --unit=fdmr-backfill132 --uid=fdmr --gid=fdmr -p MemoryMax=4500M -p AllowedCPUs=12-19 -p Nice=10 \
  --setenv=PYTHONPATH=/tmp/fdmr-132/python --working-directory=/tmp/fdmr-132 \
  /bin/sh -c "/home/fdmr/venv/bin/python tools/validation/backfill_history.py /srv/fdmr-data/store/ledger/sf-bay-delta.sqlite \
    /srv/fdmr-data/store/fdmr.sqlite /srv/fdmr-data/scratch/reruns132/backfill_done.json --dry-run > /srv/fdmr-data/scratch/reruns132/backfill.log 2>&1"
```

Then the same command without `--dry-run`. The next snapshot (`tools/validation/snapshot.py`) then carries the climatology skill, once a deploy of this branch's `fdmr_runner.ledger` is live.

## The solver shadow's record (#132)

`tools/validation/solver/shadow_record.py` adds a cycle's published `shadow.json` to `tools/validation/solver/shadow.json`, which the report reads (check `bd-solver-shadow`). It can read the public copy, from anywhere:

```sh
python tools/validation/solver/shadow_record.py https://tripofisch.com/sturgeon/bay-delta/data/sf-bay-delta/current/shadow.json
```

## Outside review

Outside experts' review of the validation reports is the owner's to arrange (#132).
