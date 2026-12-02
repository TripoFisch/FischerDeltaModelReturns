# A documented release traced back from the stations that saw it (#196)

The viewer's "Where did this come from?" (#196) runs the published flows backward. Its round-trip tests release water forward, see it at a station, trace it back, and find the release (crates/fdmr-compute `network/backward.rs`, `region.rs`). This is the issue's other check: a real release, measured where it went, traced back from those measurements on that year's flows.

## The release: USGS dye, Mossdale, 28 April 1997

USGS Open-File Report 98-285 (Oltmann 1998, ref:oltmann1998dye) records the release:
- **What and where:** 12.7 gallons of rhodamine WT, poured into the San Joaquin at Mossdale.
- **When:** at noon on 28 April 1997, an hour before 50,000 salmon smolts were let go there.
- **Conditions:** the head of Old River's temporary barrier was in, the exports were cut back, and the river ran a 30-day pulse flow.

Automatic samplers took water every hour at nine stations. Three are scored here; `oltmann_1997.toml` gives every number with its page.

| Station (USGS gauge) | What was measured | Read from |
|---|---|---|
| San Joaquin at Stockton, below Garwood Bridge (11304810), 13 miles down | hourly 4.3, 10.5, 3.8, 0.6 ug/L from 21:00 on the 28th: about 10 hours after the release, 4 hours to pass | text p. 13, figure 9 at 300% |
| Turner Cut near Holt (11311300), about 10 miles further | first in late on the 29th, peak 0.8 ug/L about 11:00 on the 30th, back and forth with the tide for days | text p. 14, figure 10 at 150-300% |
| Middle River south of Columbia Cut (11312685, Middle River near Holt) | a broad peak of about 0.13 ug/L near 10:00 on 3 May | figure 11 at 110-250% |

**Not scored:**
- The San Joaquin at Middle River: the map gives no gauge, so its place is not certain enough to trace from.
- The four stations where dye was barely or perhaps not seen: Old River and Middle River UVMs, Jersey Point and Grant Line Canal.

**Times:** the report does not say its clock. It is taken as PST, as the USGS keeps its California records.

**The flows:** DWR's historical DSM2 study, the 2023.01 update for 1990-2021 (ref:dwr2023dsm2input), run by HYDRO as the #169 experiments run it. It includes the barrier, the exports and the pulse flow as they were.

## What is scored

`fdmr_runner.backtrace` runs the browser's own network engine from Python (`fdmr_py.NetworkParcels`) on the run's flows, published as the viewer reads them:
- 4,000 parcels;
- the viewer's dispersion of 50 m²/s.

**Forward.** Released at Mossdale at noon, carried forward: the modelled passage at each station against the measured one.
- This asks whether the flows carry the water there in time.
- Whatever the forward run misses, the backward one will miss too.

**Back.** Traced back from each station over the hours its dye was measured, each hour weighted by the concentration then. Three things are scored:
- **The time:** when the water traced back passed Mossdale, within 1 km of the release point. Its centre, the weighted mean time, is set against noon.
- **The place:** where that water was at noon. The score is the median distance along the channels from the release point, and the share within 2 and 5 km.
- **The source:** the share booked to each inflow by two days before the release.

**The bars**, set before any 1997 run:
- **Time:** the centre within a fifth of the station's measured travel time. That is 2.0 h at Stockton, 9.4 h at Turner Cut and 23.6 h at Middle River.
- **Place:** the median within a fifth of the station's distance from the release along the channels. The script computes it; about 4.7, 7.8 and 9.2 km.

**The round trip** on the same flows. The trace is run again from the forward run's own passage at each station, weighted by it. What the round trip misses belongs to the engine. What the measured trace misses beyond that belongs to the flows, or to the reading of the figures.

**Why the passage is weighted, and what one station can't tell.**

The water at a station at one moment was, earlier, spread along its whole path. Traced back from a single moment, it passes the release place over a spread of times. In flow that is steady along the reach, that spread is skewed late or early by as much as the forward cloud is skewed.

Weighting the backward traces by the measured passage removes that skew. In steady flow, the weighted backward passage at the release place is the forward passage's autocorrelation, centred on the release. Each hour's trace gets 500 parcels when there are more than four hours, and 4,000 otherwise. Middle River has only its peak, so its trace keeps a skew of the order of its reading's half day.

Stations downstream of a single release fix the place given the time, and the time given the place, not both. This scores each given the other, as the release is documented.

## Tried on the live cycle's flows, and on a river with a known answer

**A river with a known answer** (python/tests/test_backtrace_case.py). Three 5 km channels at 0.5 m/s:
- released at 2.5 km and seen at 12.5 km;
- traced back from the passage, the water passed the release place within half an hour of the release, was within 2.5 km of it (median), and came in by the river;
- the shares add up to the whole;
- the case script, given that case, meets every bar.

**The live cycle's Delta flows of 17 November to 3 December 2026** (the published files, the case moved to noon on 20 November). This tried the scoring on the real network:
- it took 2.5 minutes and 80 MB;
- the San Joaquin was low, so the water took 125 hours to reach Stockton, not 10;
- the round trip passed Mossdale 13 hours early, and at the release time its median was 22 km from it.

At that flow the tide mixes the water about Stockton far more than the river carries it down. So most of the water seen at Stockton over the passage was already near Stockton at the release time, and the trace says so. It is not a failure of the engine. It is how little a station tells about a source when its water takes five days to come and the tide moves it more than the river does. The 1997 pulse flow, about 10 hours to Stockton, is the case this is meant for.

## Runner commands

Run these one after the other, as fdmr, under systemd-run capped at 4.5 GB. The script takes the experiments' own lock for HYDRO and nices itself, like `fdmr_runner.experiment`: do not wrap it in flock.

The branch changes Rust (`fdmr_py.NetworkParcels`), so its `fdmr_py` is built into a folder of its own and put first on `PYTHONPATH`. The deployed venv is not touched.

```sh
cd /tmp && rm -rf fdmr-196b && git clone -q --branch claude/backtrace-196b --depth 1 \
    https://github.com/TripoFisch/FischerDeltaModelReturns.git fdmr-196b
PY=<the runner's python, as the cycle uses it>
```

### 0. DWR's 2023.01 historical inputs, if not already there

This is the #169 README's step 0 (tools/validation/history/README.md). Skip it if `/srv/fdmr-data/dsm2/inputs/dsm2-2023.01-historical` holds `study_template/historical/config.inp` below it (DWR's zip puts it under `dsm2_2023.01_historical_update/`; installed on the runner 2 Dec 2026). The run takes the set from dsm2.toml's `older_inputs`.

### 1. The branch's fdmr_py (about 5 minutes, about 1.5 GB)

```sh
systemd-run --unit=fdmr-196b-build --uid=fdmr --gid=fdmr -p MemoryMax=4500M --wait \
  --setenv=CARGO_TARGET_DIR=/tmp/fdmr-196b/target --working-directory=/tmp/fdmr-196b \
  /bin/sh -c "$PY -m pip install -q --no-deps --target /tmp/fdmr-196b/pylib ./crates/fdmr-py > /tmp/fdmr196b_build.log 2>&1"
```

### 2. HYDRO for April-May 1997, the day files, the scores (about 10 minutes, under 1.5 GB)

```sh
systemd-run --unit=fdmr-196b-dye --uid=fdmr --gid=fdmr -p MemoryMax=4500M \
  --setenv=PYTHONPATH=/tmp/fdmr-196b/pylib:/tmp/fdmr-196b/python --working-directory=/tmp/fdmr-196b \
  /bin/sh -c "$PY tools/validation/backtrace/oltmann_1997.py regions/sf-bay-delta /srv/fdmr-data/scratch/dye1997 \
    > /tmp/dye1997.log 2>&1"
```

What each part takes:
- **HYDRO:** 1997-04-10 to 05-09 (30 days), about 1-2 minutes.
- **Publishing:** 20 to 9 May (19 days), about a minute.
- **Tracing:** forward once, back from about 80 hours of passages, and the round trips, a few minutes at 1-3 s a trace. The trial on the live flows peaked at 80 MB.
- **Disk:** the run folder, under 2 GB. `/srv/fdmr-data/scratch/dye1997` can go once the results are sent back.

Please drop `/srv/fdmr-data/scratch/dye1997/oltmann_1997.json` and the two logs into the notes folder. Its numbers go into this README and the validation page.

To score again on the same flows (seconds), without HYDRO:

```sh
cd /tmp/fdmr-196b && PYTHONPATH=/tmp/fdmr-196b/pylib:/tmp/fdmr-196b/python $PY tools/validation/backtrace/oltmann_1997.py \
  regions/sf-bay-delta /srv/fdmr-data/scratch/dye1997 \
  --reach /srv/fdmr-data/scratch/dye1997/published/delta.json /srv/fdmr-data/scratch/dye1997/published/delta
```

## Results

Not yet run: the runner's results go here.

## Limits

- **The clock** is assumed PST. Were it PDT, release and arrivals alike would be an hour earlier in UTC, against a tide an hour later.
- **The figures** were read by eye from a scanned report:
  - Stockton's hourly samples, to about 0.3 ug/L;
  - Turner Cut's curve, about every three hours;
  - Middle River, only its broad peak.
- **The barrier's culverts:** some dye went through the head of Old River barrier's culverts (p. 15). That goes as DWR's historical gates have it.
- **The grid:** the published geometry is drawn from the region's DSM2 grid (`dsm2.toml` `grid`), and the run's channels are DWR's 2023.01 historical grid, matched by channel number.
- **Our own solver** is not run here, only HYDRO. `--flows ours`, as `fdmr_runner.experiment` has it, could be added.
