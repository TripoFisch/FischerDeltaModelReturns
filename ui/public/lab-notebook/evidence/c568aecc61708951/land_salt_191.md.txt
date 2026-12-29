# #191: why `soil-store` reads fresh, and the land's own salt

Made 30 Nov 2026 from the experiments' fixed-block runs (runner_jobs_15, main 183b13f; `exp124_drains_fixed.tgz`), DWR's DSM2 inputs of 2026-04-16 (ref:dwr2026dsm2input) and DeltaCD at 165022f (ref:dwr_deltacd). Tools: `land_salt_191.py` (rule-outs and replays), `drains_128.py` (the scorer). Numbers: `ruleouts_191.json`, `offline_191.json`, `results.json`. Conductance is in uS/cm.

On the long monthly record (MWQI 1985-2004, 30 islands), #173 scored `soil-store` at a mean of 617 against 970 measured. The modelled drain over the measured ran from 0.21 (Empire Tract) to 1.40 (McCormack-Williamson Tract).

## The rule-outs

### 1. The years: not the cause

- **DCD's flows:** each unit's take over drain is the same in both eras. Empire 0.65 in 1985-2004 against 0.75 in 2014-2023; Staten 0.21 against 0.20; Orwood 0.33 against 0.35; Terminous 0.82 against 0.86.
- **The channels by the islands:** DWR's discrete conductance (ref:dwr_wq_discrete), medians in MWQI's main years (1987-1994) against the runs' judged days:

  | Station | 1987-1994 | Judged days |
  |---|---|---|
  | San Joaquin at Potato Point (D26) | 300 | 376 |
  | Old River at Bacon Island | 560 | 578 |
  | Old River at Rancho Del Rio (D28A) | 594 | 568 |
  | San Joaquin at Twitchell Island (D16) | 793 | 674 |

  By the worst islands, the runs' years are if anything saltier. Near Jersey Island the runs' years are saltier still (Emmaton 1,660 against 3,246). 2015 and 2021 were critically dry.
- **The drain over the channel:** measured on the worst islands (MWQI against the nearest channel station, 1985-2004), it is 2.8 to 5.4: Empire 5.35, Orwood 4.56, Terminous 3.06, Staten 2.82.

### 2. The take and drain flows: the gap is in the flows as the units see them

A store at its own level drains about its node's salinity times (water taken / water drained). DCD's take over drain at the worst islands' drain nodes, 2014-2023:

| Island | Take / drain at its drain nodes |
|---|---|
| Staten | 0.20 |
| Orwood | 0.35 |
| Empire | 0.75 |
| Terminous | 0.86 |
| Jones Tract (lower) | 0.23 |
| Jones Tract (upper) | 0.19 |
| Victoria | 0.30 |
| Pescadero | 0.39 |

A unit that drains five times what it takes cannot drain saltier than its node, while the measured drains run 3 to 5 times their channel. Rule-out 3 shows why the flows look like this at a node.

### 3. Station to unit: the stations are right, the units are not islands

- **The stations:** every MWQI station sits on its DeltaCD subarea. The subarea's drain nodes lie within 0.25 km of it: Empire's 245 at 0.04 km, Staten's 269 at 0.12 km, Orwood's 85 at 0.08 km.
- **The units:** DCD diverts each island at many nodes but drains it at one or two (`diversion_factors_dsm2.csv`, `drainage_factors_dsm2.csv`).

  | Island | Diverts at | Drains at |
  |---|---|---|
  | Staten | 11 nodes | 2 |
  | Empire | 5 | 1 |
  | Orwood | 6 | 1 |
  | Terminous | 6 | 2 |
  | Clifton Court | 4 | 1 |
  | Victoria | 19 | 2 |

  The law's land unit is per node. So at Staten's main drain node, 269, the unit drains 89% of Staten's drainage but takes 7.5% of its diversion; the rest is taken at nodes whose units drain other islands' water.
- **The same flows, shared to each island** (each subarea's share of a node's flow: its factor times its area, over all the subareas' at the node; `land_salt_191.py`): the take over drain is 1.29 to 3.4 per island, and 1.77 over the whole Delta.

  | Island | Take / drain over the island |
  |---|---|
  | Staten | 1.37 |
  | Empire | 1.75 |
  | Orwood | 1.76 |
  | Terminous | 1.29 |
  | Clifton Court | 3.02 |
  | Pescadero | 3.43 |

  **This is the largest single cause on the worst islands.**
- **Units per island (offline):** the overall bias goes (geometric mean of modelled over measured 1.09, against 0.45 for the units per node at their own level). The islands then split instead: the eastern peat tracts stay fresh (Empire 0.32, Staten 0.35, Terminous 0.38) and the western and central islands turn salty (Brannan 3.65, Jersey 3.10, Twitchell 2.65). The island unit needs DeltaCD's diversion factors in the region's data and a change to how the block builds its units, so it is a follow-up, not in this branch.

### 4. The start: not the cause of the freshness, but the runs have not reached their own level

- **The stores were still filling.** At the end of each run they held 1.2 to 6.5 times the salt they started with, and they had taken 1.1 to 1.9 times what they returned.

  | Run | Held at the end / at the start | Taken / returned |
  |---|---|---|
  | 2015 | 6.3 | 1.79 |
  | 2021 | 4.9 | 1.44 |
  | 2018 | 2.6 | 1.92 |
  | 2023 | 1.2 | 1.13 |

  Holding times (store over mean drain) are 119 to 402 days; the runs are 12 to 18 months.
- **At their own level the worst islands read fresher still,** because their units drain more than they take. Judged days against own level: Staten 81 to 48, Empire 270 to 258, Orwood 250 to 224, Terminous 204 to 183. The own level is the run's last year, cycled ten times in the replay.
- **Sherman Island reads 2.6 times saltier at its own level:** the same days' mean goes from 2,163 to 5,584, against 2,875 measured. Sherman's same-day fit as run (KGE 0.59) owes much to the start at DWR's level.
- **Suisun's managed wetlands land within USGS's bounds at their own level:** in July 2018, 88% of the area is above 2 ppt and 32% above 9 ppt. The bounds are 64-100% and at most 42% (ref:schacter2021). As run it was 39% and 2%.
- **The channels' own start does not matter much.** Before an experiment's judged days, the channels are still filling with salt from zero. Scoring judged days only (now `drains_128.py`'s default) moves the soil store's season mean from 617 to 603.
- **For the live trial (#191 step 3):** a 120-day cycle from DWR's level never reaches the stores' own level. The store must carry its state between cycles or start from a pass before. `--store-passes` does the latter in the experiments.

### 5. The comparison: not the cause

- **Median against mean:** monthly means of the samples in place of medians lower the measured island-months by 3% (937 against 967).
- **The readings:** 1,991 of the 2,027 samples are field specific conductance, which is at 25 degC by definition; 36 are the laboratory's.
- **Sampling with the pumps running** cannot be tested from the record. The modelled monthly mean is a time mean of the drain.

## The land's own salt

Each source is sized from its own data, never from the drain samples. Values are in `regions/sf-bay-delta/land.toml`, each with its source. It is conductance x water depth per year (uS/cm m/yr); salt given by mass converts at 0.60 mg/L per uS/cm, the slope of DWR's drain TDS against EC (ref:jung2000dicu, Figures 8c and 9c: 0.608 northern Delta, 0.590 southeastern).

| Source | Lowland | Upland | How it is sized |
|---|---|---|---|
| Groundwater | 251 | 208 | DCD's groundwater, 0.46 / 0.38 m/yr: its share g (0.25-0.35) of applied water and seepage, which DCD takes off the islands' diversion and seepage, so the units' take misses it. Times 546 uS/cm, the 2-m wells' reduced groundwater on Twitchell Island (ref:deverel2007drain, Figure 14), the river's water that seeps in under the levees. |
| Fertilizer | 51 | 51 | The UC cost studies' sulfate salts per crop, as calcium sulfate (ref:uc_coststudies_delta), weighted by the Delta's 2016 crop areas (ref:dpc2020agriculture): 30.6 g/m2/yr. Crop uptake of S and Ca is not taken off, so this is high; without the tomatoes' gypsum it is 11.8 g/m2/yr. |
| Peat | 95 | 0 | The Delta's median oxidative carbon loss, 500 g C/m2/yr in 2010 (ref:deverel2010subsidence), times sulfur per carbon of 0.027 (peat S 0.5-1%, ref:deverel2007drain, over Twitchell's organic carbon 18-39%, ref:fujii1998twitchell): 57 g/m2/yr as calcium sulfate. |

Limits of the evidence:
- **Groundwater** is measured on one island only. The shallower water at 0.3-2 m reads 700-3,300 (ref:fujii1998twitchell, Table A1) and 1,940 (ref:deverel2007drain), but it holds the root zone's own leachate, which the store already carries. Scored as a sensitivity (+groundwater@1940 below), it overshoots twofold.
- **Peat's sulfur content** is from non-Delta peat literature; no Delta measurement was found.
- **Peat islands draining saltier than mineral-soil islands:** no source shows this with numbers. Deverel et al. (2007) found more Ca, Mg and SO4 in Twitchell's drains than evaporated river water gives, and put it to the peat.

## Scores

`drains_128.py`, judged days only. "As run" is the real fixed-block runs. Every other column is an offline replay (`land_salt_191.py replay`): each store at its own level (the run's last year cycled ten times), with the sources added. The replay rebuilds each store's daily salt from the run's drains and DCD's flows (it matches the block's ledger within 0.3%). It leaves out one feedback: a saltier drain makes its node, and so the next take, saltier. Its numbers are estimates until the runner runs (below) replace them.

| Measure | prescribed | soil-store as run | own level | +groundwater | +fertilizer | +peat | +all three | island units |
|---|---|---|---|---|---|---|---|---|
| Same days (n 17): r | 0.42 | 0.97 | 0.97 | 0.97 | 0.97 | 0.97 | 0.97 | 0.97 |
| Same days: KGE | -0.08 | 0.59 | -0.66 | -0.76 | -0.68 | -0.73 | -0.84 | -1.38 |
| Same days: mean (measured 2,875) | 1,187 | 2,163 | 5,584 | 6,050 | 5,684 | 5,712 | 6,278 | 6,860 |
| Season (268 island-months): r | 0.24 | 0.45 | 0.51 | 0.54 | 0.52 | 0.53 | 0.55 | 0.48 |
| Season: KGE | 0.12 | 0.24 | 0.35 | **0.50** | 0.41 | 0.44 | 0.43 | 0.16 |
| Season: mean (measured 970) | 931 | 603 | 597 | 1,035 | 687 | 746 | 1,275 | 1,316 |
| Islands: geometric mean of modelled / measured | 1.04 | 0.55 | 0.45 | 1.06 | 0.59 | 0.68 | 1.37 | 1.09 |
| Islands: spread (sd of the log ratio) | 0.53 | 0.63 | 0.83 | 0.53 | 0.69 | 0.61 | 0.49 | 0.68 |
| Islands within 1.5 times | 18/30 | 12/30 | 10/30 | 15/30 | 13/30 | 14/30 | 11/30 | 15/30 |
| Median island r (seasonal pattern) | 0.47 | 0.21 | 0.51 | 0.55 | 0.55 | 0.55 | 0.52 | 0.58 |

#173's all-days scores (prescribed / salt-balance / soil-store): same days r 0.10 / 0.17 / 0.87, KGE -0.36 / 0.10 / 0.36; season r 0.23 / 0.47 / 0.47.

### Island by island

Modelled mean over measured mean, season by island:

| Island | Measured | prescribed | as run | own level | +groundwater | +fertilizer | +peat | +all | island units |
|---|---|---|---|---|---|---|---|---|---|
| McCormack-Williamson Tract | 288 | 1.73 | 1.40 | 1.29 | 2.98 | 1.64 | 1.85 | 3.88 | 1.25 |
| Rio Blanco Tract | 1,071 | 0.90 | 0.81 | 0.84 | 1.32 | 0.95 | 0.94 | 1.52 | 0.49 |
| Staten Island | 720 | 0.79 | 0.12 | 0.06 | 0.53 | 0.16 | 0.24 | 0.81 | 0.35 |
| Moss Tract | 847 | 1.11 | 0.74 | 0.71 | 1.39 | 0.85 | 0.89 | 1.72 | 0.83 |
| Mossdale | 932 | 0.94 | 0.87 | 0.89 | 1.57 | 1.05 | 0.90 | 1.74 | 0.80 |
| Subarea 158 | 1,226 | 0.41 | 0.55 | 0.85 | 1.65 | 1.03 | 1.03 | 2.00 | 0.88 |
| Terminous Tract | 782 | 0.68 | 0.25 | 0.21 | 0.65 | 0.30 | 0.38 | 0.90 | 0.38 |
| Tyler Island | 601 | 0.91 | 0.59 | 0.55 | 1.27 | 0.69 | 0.82 | 1.68 | 1.11 |
| Bouldin Island | 457 | 1.87 | 0.59 | 0.46 | 1.29 | 0.63 | 0.78 | 1.78 | 2.11 |
| Clifton Court | 4,849 | 0.24 | 0.33 | 0.42 | 0.54 | 0.45 | 0.47 | 0.61 | 0.63 |
| Jersey Island | 1,730 | 0.74 | 1.44 | 1.70 | 1.90 | 1.74 | 1.78 | 2.01 | 3.10 |
| Grand Island | 436 | 1.31 | 0.61 | 0.51 | 1.47 | 0.70 | 0.87 | 2.03 | 1.43 |
| Twitchell Island | 909 | 1.40 | 0.68 | 0.68 | 1.06 | 0.76 | 0.82 | 1.29 | 2.65 |
| Prospect Island | 684 | 0.76 | 0.56 | 0.56 | 1.35 | 0.72 | 0.86 | 1.81 | 0.75 |
| Venice Island | 508 | 1.50 | 0.89 | 0.89 | 1.66 | 1.05 | 1.18 | 2.11 | 1.42 |
| Orwood Tract | 1,204 | 0.70 | 0.19 | 0.15 | 0.41 | 0.20 | 0.24 | 0.56 | 0.72 |
| Holland Tract | 1,090 | 0.97 | 0.52 | 0.46 | 0.85 | 0.54 | 0.61 | 1.08 | 1.46 |
| Webb Tract | 1,238 | 0.89 | 0.72 | 0.72 | 1.04 | 0.79 | 0.84 | 1.23 | 1.21 |
| Mandeville Island | 550 | 1.63 | 1.03 | 0.90 | 1.83 | 1.09 | 1.25 | 2.38 | 1.84 |
| Bacon Island | 601 | 1.64 | 0.55 | 0.38 | 1.09 | 0.52 | 0.65 | 1.50 | 2.21 |
| Empire Tract | 1,367 | 0.42 | 0.18 | 0.16 | 0.43 | 0.21 | 0.26 | 0.59 | 0.32 |
| Palm Tract | 985 | 0.86 | 0.26 | 0.20 | 0.53 | 0.27 | 0.33 | 0.72 | 0.84 |
| Rindge Tract | 907 | 1.06 | 0.30 | 0.21 | 0.58 | 0.28 | 0.35 | 0.79 | 0.43 |
| Jones Tract (lower) | 665 | 1.35 | 0.31 | 0.12 | 0.71 | 0.24 | 0.35 | 1.06 | 0.90 |
| Jones Tract (upper) | 844 | 2.93 | 0.76 | 0.14 | 0.61 | 0.24 | 0.32 | 0.89 | 0.95 |
| Victoria Island | 548 | 1.54 | 0.52 | 0.36 | 1.14 | 0.52 | 0.65 | 1.59 | 2.25 |
| King Island | 570 | 1.69 | 0.93 | 0.85 | 1.50 | 0.98 | 1.07 | 1.85 | 0.69 |
| Pescadero District | 1,727 | 0.85 | 0.47 | 0.33 | 0.71 | 0.40 | 0.47 | 0.93 | 2.39 |
| Brannan Island | 788 | 1.14 | 1.73 | 2.21 | 2.69 | 2.31 | 2.39 | 2.97 | 3.65 |
| Andrus Island (lower) | 414 | 2.17 | 0.72 | 0.50 | 1.40 | 0.68 | 0.84 | 1.92 | 2.54 |

## Reading

- **Why it reads fresh.** Three things together, none of them the years or the comparison:
  1. **The units.** The per-node units take a fraction of what their islands take, because DCD diverts an island at many nodes and drains it at one or two (rule-outs 2-3).
  2. **The groundwater.** DCD supplies a quarter to a third of the islands' water from groundwater, and the law gives that water no salt.
  3. **The start.** The runs end before the stores reach their own level. This works the other way at the worst islands, and makes Sherman Island look better than its own level.
- **The land's own salt.** Groundwater, sized at the reduced groundwater's 546, takes the season mean from 597 to 1,035 (measured 970), with KGE 0.50 against prescribed's 0.12. Fertilizer and peat each add 90-150. All three together overshoot (1,275).
- **What it does not fix.** The worst islands (Empire, Orwood, Staten, Terminous, Palm, Rindge) stay at 0.4-0.65 of measured with groundwater, because their units still drain much more than they take. That is the units' problem (rule-out 3), not missing salt. The western islands (Jersey, Brannan) are too salty with or without sources, and Sherman's same days are 2 times too salty at their own level.
- **Prescribed stays the default.** Switching is the owner's decision.
- **Next:**
  - The runner runs below, to replace the replay's estimates.
  - Then the island units (a follow-up).

## Runner commands (for the coordinator)

On a clone of `claude/drains-191` with `PYTHONPATH=<clone>/python`. WORK is runner_jobs_15's `/srv/fdmr-data/scratch/exp124`, which keeps every scenario's daily series. Only the as-built scenarios run; the others are scored as they are. OUT is a scratch folder, so the published experiment results are untouched. Two passes put each store near its own level.

```sh
cd <clone>/python
for e in false-river-barrier-2015 false-river-barrier-2021 suisun-gates-2018 suisun-gates-2023; do
  nice -n 10 /home/fdmr/venv/bin/python -m fdmr_runner.experiment ../regions/sf-bay-delta \
    /srv/fdmr-data/scratch/exp124 /srv/fdmr-data/scratch/exp191-out --only $e --scenario as-built --rerun \
    --store-passes 2 \
    --transport soil-store,soil-store+groundwater,soil-store+fertilizer,soil-store+peat,soil-store+all \
    >> /tmp/exp191.log 2>&1
done
/home/fdmr/venv/bin/python ../tools/validation/land_drains/drains_128.py score /srv/fdmr-data/scratch/exp124 \
  --out /tmp/drains_191.json
/home/fdmr/venv/bin/python ../tools/validation/transport/transport_124.py ../regions/sf-bay-delta \
  --work /srv/fdmr-data/scratch/exp124 --json /tmp/transport_191_experiments.json
cd /srv/fdmr-data/scratch/exp124 && tar czf /tmp/exp191_drains.tgz */as-built/transport_soil-store*.json
```

**Time.** Each experiment's as-built scenario runs HYDRO and QUAL once (6-10 min), then 5 laws x 2 passes of the transport block at 7.5-11 min each. That is about 85-120 min per experiment and 6.5-7.5 h in all, on the E-cores at nice 10.

**Memory.** runner_jobs_15 (3 laws, all 8 scenarios, one process) peaked at 7.6 GB. The per-experiment loop above runs one scenario at a time, each law and pass after the one before, and keeps nothing between experiments. Watch the first experiment's peak under `systemd-run` (MemoryPeak), and run it when no other heavy job is due, as runner_jobs_15's note says.

`transport_124.py` judges every law file it finds against QUAL, the variants as well (the 5% MAE rule), so the channels' verdict comes with the drains'.
