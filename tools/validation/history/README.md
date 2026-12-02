# Historical experiments: the Fischer Delta Model's Mossdale releases (#169) and the 1977 Dutch Slough barrier (#170)

Two past events, each run on today's chain in both of the model's versions (#172):
- **dsm2:** DWR's HYDRO and QUAL.
- **ours:** our own solver (`--flows ours`) and our own transport block (`--transport`).

Each is set beside what was measured, or beside another model. The experiments are in `regions/sf-bay-delta/experiments_history.toml` and their data in `regions/sf-bay-delta/experiments/<name>/`. They run with `fdmr_runner.experiment --experiments experiments_history.toml`, and `history_169_170.py` sets the results side by side.

They are kept out of `experiments.toml` so that the routine runs of every experiment (#124, #156) do not pick them up: they need an input set and tables of their own.

## #169: the Fischer Delta Model's Mossdale tracer releases (2000, 2001)

**What is compared.** SJRG-24 (Flow Science for the San Joaquin River Group Authority, 2 June 2005; ref:flowscience2005sjrg24) ran the Fischer Delta Model, the model this project revives, run by its own operators. It made seven 24-hour conservative-tracer releases at Mossdale:
- 17, 18 and 28 April 2000;
- 30 April and 1, 7 and 8 May 2001.

Table 2 (printed p. 14) gives the share of each release, in percent, by 30 September:
- exported by the CVP and the SWP;
- diverted at Los Vaqueros and the Contra Costa Canal;
- passing Old River west of the head barrier, Stockton, Turner Cut, Columbia Cut, Little Connection Slough, Middle River west of Medford Island, and Martinez.

Table 3 (p. 15) gives the same with Martinez's tide shifted a week later. Both tables are in `experiments/mossdale-tracer-<year>/fdm.csv`, checked against the printed pages.

The releases were in 2000 and 2001; 2005 is only the report's date. These are model results, not measurements. A difference is a finding: record it, and don't tune to it.

**The run.**
- **Inputs.** DWR's historical inputs for the year: the DSM2 2023.01 historical update, 1990 to 2021 (ref:dwr2023dsm2input). The region's own 2026 set begins in September 2014.
- **Run window.** From 1 March to 30 September, as the FDM's own runs ended.
- **The tracer.** It is given to the San Joaquin's inflow at Vernalis, DSM2's nearest inflow, for the 24 hours of each release. The FDM injected 10 cfs at 1,000,000 mg/L just south of Mossdale Landing. Shares are what count, so the inflow's whole water is marked. DSM2 has a few small diversions between Vernalis and Mossdale; whatever they take counts in neither column.
- **QUAL.** It carries each release as a constituent of its own, in a study beside the salinity study.
- **Our block.** It carries each release on the same water.
- **How the shares are counted** (`fdmr_plugins.dsm2.history.Fluxes`):
  - through a channel end, each 5-minute record's flow times the concentration there;
  - out of the Delta, by DSM2's external flows `cvp`, `swp`, `cccoldr` (Los Vaqueros) and `ccc`.
- **Scenarios.** "historical"; and "shifted-tide", Martinez's stage moved 7 days later in the run's own copy of the boundary file.

**Where the FDM's places are in DSM2.** Each was found from DWR's v8.2 grid by coordinates. `--check` confirms each channel's nodes in the run's own grid.

| Place | DSM2 | Counted toward |
|---|---|---|
| Old R. west of the head barrier (to NW) | channel 54, DWR's ROLD074 | node 48 |
| Stockton ship channel (toward the Bay) | channel 20, DWR's RSAN058 | node 21 |
| Turner Cut (to SW) | channel 172 | node 140 |
| Columbia Cut (to SW) | channel 160 | node 133 |
| Little Connection Slough (to NW) | channel 314, between Venice Island and Empire Tract | node 243, away from the San Joaquin |
| Middle R. west of Medford Island (NW) | channel 161 | node 134 |
| Martinez (west) | channel 441 | node 361, the boundary |

Little Connection Slough's channel and direction are the least certain. Check them against the FDM's map (Figure 1).

## #170: the 1977 Dutch Slough barrier

**What happened.** DWR closed Dutch Slough with a rock barrier, finished on 22 September 1977. The two DWR reports disagree on its removal: on 13 January 1978 in DWR's report of the year's operations (Bulletin 132-78, ref:dwr1978b132, pp. 19-20), and by 8 February in its review of the drought (ref:dwr1978drought, pp. 33-35; Figure 17 marks 8 February). The run takes 13 January, and the barrier's effect is judged up to then, so either date gives the same September-December comparison; only a winter replay needs both. It was not a full closure: "with siphon and flapgates" it "allowed westward flow at ebb tide and prevented eastward flow" (Bulletin 132-78), sending the saltier water of Dutch and Sand Mound sloughs out to False River and the San Joaquin. A False River barrier was proposed that year but not built, so none is in the run.

Hugo B. Fischer modelled these barriers himself (ref:fischer1983barriers). His report has not been obtained; if it is, it gives a third comparison.

**The barrier, three ways.** The rock is modelled as DWR models the West False River barrier: a gate with its weir crest at +20 ft, installed between the two dates. Here it is placed at Dutch Slough's west end (channel 274 at node 223, by Big Break), so DWR's Dutch Slough station DSJ is on its landward side, as Figure 17 has it. Check the place against Figure 18 (p. 35). How much the siphon and flapgates passed is not known, so the run brackets it:

| Scenario | Dutch Slough | |
|---|---|---|
| `full-closure` | the rock alone: nothing passes | the bound |
| `one-way-36` | the rock and 36 flapgated pipes of 2 ft radius (coefficient 0.6), water out westward only, from channel 274 into node 223 (DSM2's `unidir_to_node`) | about 2,000 cfs at a foot of head |
| `one-way-9` | the same with 9 pipes, as DWR builds its Old River at Tracy barrier's culverts (ref:dwr2026dsm2input) | about 500 cfs at a foot of head |
| `no-dutch-barrier` | none | the barrier's effect is this less each of the others |

**The other 1977 barriers** (Bulletin 132-78, pp. 19-21):

| Barrier | 1977 | In the run |
|---|---|---|
| Old River east of Clifton Court | finished in July 1977, let water in eastward at high tide; removed January-February 1978 | in every scenario, 31 July 1977 to 31 January 1978: at DWR's Old River at Tracy barrier, the grid's nearest, at that channel's east end (channel 79, node 68; DWR's own gate holds the west end), built as DWR builds that barrier (a weir 75 ft wide at +4.36 ft, 9 flapgated pipes passing water eastward only). Its place east of Clifton Court and its exact dates are not known |
| Old River fish closure (the four-party agreement) | 28 October to 2 December 1977 | in every scenario, on those dates: closed outright at the end of Old River's first channel below its head (channel 54, node 48; DWR's head of Old River gate holds node 8). So it is in for Polaris's cruise of 10 November, not that of 27 September |
| San Joaquin near Mossdale | finished in July 1977, breached in August; removed January-February 1978 | not modelled: breached before the judged months, and how far is not known |
| Indian Slough and Rock Slough, round the Contra Costa Canal's intake pool | 1977 | not modelled: where they stood in today's grid and what they let through are not known. Contra Costa's draw is Dayflow's in every scenario |

DWR's own barrier gates in the 2026 input set (Grant Line, Middle River, Old River at Tracy, head of Old River, West False River) are held out; `--check` fails if one of the experiment's barriers stands at a channel end where the study already has a gate.

**What exists for 1977, and what is reconstructed.** No DSM2 input set reaches 1977: DWR's historical sets begin in 1990. So the year is forced as the live cycle forces today, from what was measured then. `prepare_1977.py` fetches it all and writes the tables. Every other series of DWR's 2026 input set comes from the same days of 2015, a drought year, as the live cycle fills what it lacks.

| Input | 1977 source | |
|---|---|---|
| River inflows, exports, Contra Costa Canal | Dayflow, daily (ref:dwr2024dayflow) | measured, as DWR summed it |
| Island water use | DWR's 2015 series, each day moved by Dayflow's gross channel depletion's change from the same day of 2015 (GCD less GCD_2015, ref:dwr2024dayflow: 0 to 130 cfs more in 1977) | reconstructed |
| Sacramento and San Joaquin EC | EMP's C3 and C10 grab samples, drawn between sample days (ref:emp2024dwq) | measured, interpolated |
| Martinez's tide | NOAA's hourly heights at the Golden Gate (ref:noaa_coops), their gaps filled with NOAA's harmonic prediction, carried to Martinez by a 13-hour linear filter, then each day fitted to Benicia's measured high and low (ref:lee2025levels) | reconstructed |
| Martinez's EC | DWR's G-model (ref:dwr2001gmodel), from Dayflow's net outflow and that tide | reconstructed |
| Temporary barriers | 1977's at Dutch Slough and on Old River are the experiment's own (above); DWR's own barrier gates are held out; the Mossdale, Indian Slough and Rock Slough barriers are not modelled | from Bulletin 132-78; their sizes assumed |
| Suisun Marsh gates | held open: built in 1988 | known |
| North Bay Aqueduct, Los Vaqueros and Victoria Canal intakes | held at zero: built later | known |
| Delta Cross Channel | held open; no record of its 1977 operation found | assumed |
| Clifton Court's gates, other gates | DWR's operating rules, 2015's gate series | reconstructed |
| Channels, islands | today's DSM2 grid | not 1977's |

On the grid: Mildred Island (flooded 1983) and Liberty Island (1998) are open water in today's grid and were farmed in 1977. A field for each would need the grid of the day.

**How well the reconstruction holds** (`experiments/dutch-slough-barrier-1977/forcing_check.json`):
- **The Golden Gate's gaps.** The gauge lacks 1,657 hours of the tables' span: all of January and February 1978, and low waters clipped in early August 1977. They are filled with NOAA's harmonic prediction, plus the measured residual across gaps of up to 12 hours (76 hours); 1,581 hours are the prediction alone.
- **The Golden Gate filter.** Fitted on water year 2015, it gives Martinez's hourly tide to 6.5 cm RMS (R² 0.981).
- **Against Benicia, filter alone.** From September to December 1977 the daily highs and lows are within 4 cm of Benicia's on average. With the measured Golden Gate it missed the January-February 1978 storms by up to 1.2 m (and the gauge's record stops for those months), hence the daily fit to Benicia.
- **After the fit.** Each day's middle moved by 4 cm on average (48 cm at most), its range scaled by 1.01 on average; the hourly highs then meet Benicia's to within 1 cm on average. Benicia is matched by construction, so it is no judge; Collinsville, Antioch and Rio Vista are.
- **The G-model's Martinez EC.** Against EMP's 46 samples at D6, by Martinez, it is 1,350 µS/cm fresher on a mean of 29,916 (4.5%), with a mean absolute difference of 2,354.

**June 1977's failed runs (#170).** The first runs on the runner stopped in June: HYDRO with "channel 807 dried up" at 22:15 on 9 June, and our solver at the same step with channel 807 (its index 533) run dry. Channel 807 is one of Paradise Cut's braids, which DWR's 2020 grid adds: shallow (bed 0 to -2 ft NAVD88), dead-ended by DWR's closed `pdc_nw` gate.
- **Not the tide or the rivers.** Our solver over 1 April to 12 June, built locally, kept the south Delta's daily highs and lows within about 0.5 ft of DWR's recovered gauge records (ref:lee2025levels): in June, Old River at Tracy Boulevard's lows averaged 1.75 ft against 1.94 measured, Grant Line Canal's 1.64 against 2.00, Mossdale's 2.27 against 2.56. The measured lows never fell below +1.5 ft there; channel 807's lowest was +1.33 ft.
- **Island water use.** Island water use was set to Dayflow's net channel depletion (CD). But Dayflow's CD is on another footing than DWR's per-node series: for July 2015 Dayflow has 4,345 cfs and DWR's series 2,902 net, and for July 1977 Dayflow has 4,352. Set to Dayflow's total, the 1977 run took about 1,450 cfs more in July than 2015's own series, for a year Dayflow itself puts at 2015's use. Nor does Dayflow's 1977 CD less its 2015 CD serve: CD is gross depletion less a rain term, 1,184 cfs in April 2015 against 60 in April 1977, which DWR's series do not carry the same way, and run so our solver dried upper Middle River (channel 126) on 8 April. Dayflow's gross depletion (GCD), without the rain, is 0 to 130 cfs a day more in 1977 than on 2015's same day; that difference is now added to DWR's 2015 days (`depletion.less`, GCD and GCD_2015 in daily.csv, from `prepare_1977.py --gross-depletion-only`).
- **Where the extra went.** It was shared among every node's diversions, including Paradise Cut's braids, whose DWR series take 3 cfs and return 3 every day. On 9 June, when 2015's own net use dipped, each of those dead-end nodes took about 3.5 cfs net, more than the braid could pass at low tide. Added use now goes only to nodes that use water net (the live cycle too; release notes). With that alone, our solver passed 9 June and ran dry on upper Middle River (channel 129) on 7 July, where node 107 then took 95 cfs against 2015's 50: the extra itself was the fault.
- **Benicia.** The boundary's tide is fitted to Benicia's recovered record, whose June 1977 middle sits 0.72 ft below Martinez's in June 2014-16, while Collinsville's and Antioch's sit 0.49 ft below theirs. Benicia's record may read about 0.2 ft low. Not changed: it is within the recovered records' datum uncertainty, and far short of what dried the channels.
- **After the fix.** Built and run locally (full-closure, our solver, six 60-day segments, 1 April 1977 to 1 March 1978), nothing ran dry. Against the recovered gauge records, monthly mean lows sat 0.0-0.45 ft below the measured at Antioch, Old River at Tracy, Grant Line Canal, Mossdale and Middle River at Mowry, and highs 0.1-0.7 ft below (Mowry's about 1 ft: DSM2's upper Middle River damps the tide). With the Old River barrier in, Tracy's lows rose to 3.17 ft in September and 3.09 in November, against 3.05 and 2.69 measured.
- **The check now catches it.** `--check` runs our solver through the whole forced year once (`ours_through` in `check.json`), which stops where a channel runs dry, as both failures did; and HYDRO over the week round the forced tide's lowest water (28 May to 4 June 1977).

**What the run is judged against.** All of it is measured, and none of it is model output.
- **EMP's grab samples of surface EC**, about 36 over the run at each of 21 stations across Suisun Bay and the western, central and southern Delta (twice a month), each at its own time. These include Big Break (D14A), by the barrier's seaward end, Jersey Point (D15) and Franks Tract (D19).
- **USGS Polaris's salinity at 1 m** from Martinez to Rio Vista, on ten cruises over the run, among them 27 September, 10 November and 8 December 1977, and 4 January and 16 February 1978 (ref:cloern2016wq). Each is compared at its own time, made PST from the record's local time. The 27 September cruise matches the issue's figures: 33.1 at the Golden Gate (outside the grid), 25.5 at Martinez, 18.4 at Roe Island, 10.1 at Pittsburg.
- **The daily highest and lowest water** at Collinsville, Antioch and Rio Vista (ref:lee2025levels). Benicia is listed too, but the boundary's tide is fitted to it.
- **Figure 17 as issue #170 reads it.** From October to mid-December, Dutch Slough averaged under 600 mg/L chloride and Blind Point about 1,200. The model's EC becomes chloride by EMP's own 1977-78 relation, Cl = 0.322 EC − 112.5 mg/L (352 samples, RMSE 134). This is an observed side by side, not the barrier's own effect. The daily records behind Figure 17 (DWR's Water Data Library) were not found online; digitising the figure is the last resort.
- **The barrier's effect.** The model's effect is "no-dutch-barrier" less each of "full-closure", "one-way-36" and "one-way-9", at DSJ, BLP, D14A, D15 and D19, while the barrier was in (22 September 1977 to 13 January 1978). The Old River barriers are in all four, so the difference is Dutch Slough's alone.

## Runner commands

Run these one after the other, never together. All run as fdmr under systemd-run, capped at 4.5 GB. `fdmr_runner.experiment` takes the experiments' own lock and nices itself: do not wrap it in flock. There are no Rust changes, so the runner's installed `fdmr_py` is enough.

```sh
cd /tmp && rm -rf fdmr-169 && git clone -q --branch claude/history-169c --depth 1 \
    https://github.com/TripoFisch/FischerDeltaModelReturns.git fdmr-169
PY=<the runner's python, as the cycle uses it>
```

### 0. DWR's 2023.01 historical inputs, once (a few minutes; 283 MB download, about 1-2 GB unzipped)

```sh
sudo -u fdmr sh -c 'cd /srv/fdmr-data/dsm2 && mkdir -p sources inputs/dsm2-2023.01-historical && \
  curl -sSfL -A fdmr-runner -o sources/dsm2_2023.01_historical_update.zip \
    "https://data.cnra.ca.gov/dataset/039928f9-5b4c-47e9-9953-69aa7bf1fd66/resource/440b59d7-a654-444b-8a39-77946fab7f89/download/dsm2_2023.01_historical_update.zip" && \
  sha256sum sources/dsm2_2023.01_historical_update.zip && \
  unzip -q sources/dsm2_2023.01_historical_update.zip -d inputs/dsm2-2023.01-historical && \
  find inputs/dsm2-2023.01-historical -name config.inp -path "*study_template/historical*"'
```

Installed on the runner on 2 Dec 2026 (SHA-256 recorded in `references.toml`, ref:dwr2023dsm2input). DWR's zip unzips to `dsm2_2023.01_historical_update/`, whose study is `study_template/historical` (not `studies/historical`, as the 2026 set has it); the experiment finds it below the set's own top folder (dsm2.toml `older_inputs`).

### 1. The check (about 20 minutes, under 2 GB)

```sh
systemd-run --unit=fdmr-hist-check --uid=fdmr --gid=fdmr -p MemoryMax=4500M \
  --setenv=PYTHONPATH=/tmp/fdmr-169/python --working-directory=/tmp/fdmr-169/python \
  /bin/sh -c "$PY -m fdmr_runner.experiment ../regions/sf-bay-delta /srv/fdmr-data/scratch/hist169-check \
    /srv/fdmr-data/scratch/hist169-check-out --experiments experiments_history.toml --check > /tmp/hist169_check.log 2>&1"
```

For each of the eight scenarios, it builds the run folder (with that scenario's barriers) and runs HYDRO over its first two days. For the 1977 runs it also runs HYDRO over the week round the forced tide's lowest water (28 May to 4 June 1977; `hydro_lowest` in `check.json`, about half a minute a scenario), and our solver through the whole year once, in the first scenario (`ours_through`; six 60-day segments, about 12 minutes, under 2 GB, nothing kept). The first two days alone did not show June 1977's failures (above). Then it looks for every station's channel and nodes, every section, each barrier's channel and node (and that no gate of DWR's study already stands there), and QUAL's `vernalis` inflow. It exits non-zero on any problem.

The 1977 experiment does not use the 2023.01 inputs. To check and run it alone while they wait, add `--only dutch-slough-barrier-1977` to steps 1-3 (about 15 minutes of the check's 20, two-thirds of step 2's time and about half of step 3's).

`/srv/fdmr-data/scratch/hist169-check-out/check.json` lists every series the 1977 run takes from 2015. Read that list for anything built after 1977 (an intake, a treatment plant) that should be held at zero.

Please drop `check.json` and the log into the notes folder. If it fails, stop there.

### 2. dsm2: HYDRO's flows, QUAL and our block beside it (about 3.5 hours, about 2 GB peak)

```sh
systemd-run --unit=fdmr-hist-dsm2 --uid=fdmr --gid=fdmr -p MemoryMax=4500M \
  --setenv=PYTHONPATH=/tmp/fdmr-169/python --working-directory=/tmp/fdmr-169/python \
  /bin/sh -c "$PY -m fdmr_runner.experiment ../regions/sf-bay-delta /srv/fdmr-data/scratch/hist169-hydro \
    /srv/fdmr-data/scratch/hist169-hydro-out --experiments experiments_history.toml --rerun --transport prescribed \
    > /tmp/hist169_hydro.log 2>&1"
```

Eight scenarios:
- **The tracer runs (four):** HYDRO 214 days, about 4 min; QUAL's EC, about 4 min; QUAL's release study, 3 or 4 constituents, about 6-8 min; our block per release, about 4 min; about 30 min each.
- **The 1977 runs (four: full-closure, one-way-36, one-way-9, no-dutch-barrier):** 334 days, about 20 min each.

The largest arrays are the tracer accounting's: the tidefile's flows and QUAL's release concentrations, under 1.5 GB. Disk: each run folder, up to about 4 GB, is deleted after its scenario.

### 3. ours: our solver's flows, QUAL and our block on them (about 8 hours, about 3 GB peak)

```sh
systemd-run --unit=fdmr-hist-ours --uid=fdmr --gid=fdmr -p MemoryMax=4500M \
  --setenv=PYTHONPATH=/tmp/fdmr-169/python --working-directory=/tmp/fdmr-169/python \
  /bin/sh -c "$PY -m fdmr_runner.experiment ../regions/sf-bay-delta /srv/fdmr-data/scratch/hist169-ours \
    /srv/fdmr-data/scratch/hist169-ours-out --experiments experiments_history.toml --rerun --flows ours \
    --transport prescribed --segment-days 60 > /tmp/hist169_ours.log 2>&1"
```

Our solver keeps every step of its window until it writes the tidefile: about 18 MB a day of the Delta, so #126's 134-day run peaked at 3-4 GB. A 214- or 334-day run would not fit in 4.5 GB in one window. So it runs in 60-day segments (`fdmr_plugins.dsm2.history.ours_in_segments`):
- Each segment starts 3 days early from DWR's initial conditions, and those days are dropped.
- Each segment is appended to one tidefile.
- That is about 1.6-2.3 GB per segment.

At #126's pace (10-15 min for 134 days) that adds about 25-40 min per scenario. Rewriting the growing tidefile once per segment adds a few minutes, and needs twice the tidefile's size on disk for a moment (up to about 8 GB for 1977).

If it runs out of memory, rerun with `--segment-days 40`. The log prints each segment's time.

### 4. Side by side (seconds)

```sh
cd /tmp/fdmr-169/python && $PY ../tools/validation/history/history_169_170.py ../regions/sf-bay-delta \
  --work hydro=/srv/fdmr-data/scratch/hist169-hydro --work ours=/srv/fdmr-data/scratch/hist169-ours \
  --json /tmp/history_169_170.json
```

Please drop into the notes folder:
- `/tmp/history_169_170.json`;
- the three logs;
- `/srv/fdmr-data/scratch/hist169-*-out/*.json`.

The scratch folders can go after that.

## What each result is compared against

| Experiment | Model ways | Compared against |
|---|---|---|
| mossdale-tracer-2000, -2001, "historical" | QUAL on HYDRO, block on HYDRO, QUAL on ours, block on ours | the FDM's Table 2: 11 places x 7 releases, in percentage points |
| ... "shifted-tide" | the same | the FDM's Table 3; and the FDM's own finding that the export share moved about 1% |
| dutch-slough-barrier-1977, all four scenarios | the same | EMP's EC and Polaris's salinity at their own times; Collinsville's, Antioch's and Rio Vista's daily highs and lows; Figure 17's chloride at Dutch Slough and Blind Point. Which of full-closure and the two one-way runs sits nearest Dutch Slough's chloride is the first thing to read |
| ... "no-dutch-barrier" less each of the others | the same | no measurement of the effect exists; Fischer's 1983 report, if obtained |

The results are to go on the validation page under "Fischer Delta Model (2005) against Sturgeon" (#169) once they are in. They are not tuned to.
