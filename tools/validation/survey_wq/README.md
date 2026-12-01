# Temperature and salinity against the fish surveys' own readings (#184)

Every fish survey tow records the water it was made in. Those readings are held out of everything the model does (no correction uses them), so they test the published temperature and salinity at places and hours the stations do not: Suisun Bay's shoals, the Delta's sloughs, the Bay's bottom water. Recorded and scored, never tuned to.

## The observation side: `observations.py`

From the fish importers' tables (`../fish_history`: run `ltmr.py` and `baystudy.py` first into the same output folder), one row per reading:

- **The Bay Study** (ref:cdfw_baystudy), from CDFW's own matrices: the midwater trawl's surface and column-average readings, and the otter trawl's bottom readings (LTMRdata keeps only the surface).
- **FMWT, STN, SKT, SLS, 20-mm, EDSM, DJFMP and Suisun Marsh**, through LTMRdata (ref:ltmrdata): surface, and bottom where the survey measures it (DJFMP, EDSM, SLS).
- The export facilities' salvage is left out: its readings are the facilities' own.

Each reading has its survey, sample, station, position, area and model reach (`../fish_history/areas.toml`), its time in UTC, its position in the water (surface, column, bottom), and its temperature and salinity, kept only if plausible (0-35 °C, 0-40 psu). Built on 30 Nov 2026 from the data then downloaded: **453,532 readings at 14,903 stations** (EDSM's and DJFMP's sites move, so most stations are visited once), **21 Aug 1969 to 24 Jul 2026**. `survey_wq_stations.csv` lists each survey's stations with their place, readings and first and last dates. Both stay outside the repository, in the importers' output folder.

## The comparison: `compare.py`, on the runner

For each reading, the cycles whose reach holds its day are found under the roots given (the published cycles and the nightly hindcasts; what-ifs skipped). The one used is the first made at or after the reading (so its hour is in that cycle's past: the analysis), or failing that the last before it (a forecast, its lead kept). The element is the reach's nearest node (the Bay's mesh) or channel (the Delta's network, a river) within `--near-m` (1.5 km). The value is at the nearest published step: for a surface or bottom reading in a reach with layers (the Bay), the top or bed third (`<day>.layers.fdf`); otherwise the depth mean. Rivers publish no salinity, so river readings are scored for temperature only. Scored with the standard measures (modelled less observed) by reach, quantity and position, by survey and by area, live and hindcast apart: `results.json` here, and every pair in `--pairs`.

**What overlaps.** The runner keeps the newest 3 published cycles and 2 hindcasts (`fdmr_runner.publish --keep`), each about two weeks of past days: late November 2026. The surveys' readings downloaded end in July 2026 (Suisun Marsh; the Bay Study, FMWT and EDSM end in December 2025). So the live record and the surveys do not meet, and will not until the surveys' autumn 2026 data are published (FMWT runs September to December; the Bay Study and EDSM monthly to weekly, on EDI months later) or the runner keeps its published days longer.

**The historical run: `historical.py` (#184, 1 Dec 2026).** DWR's historical inputs, which the experiments already run (ref:dwr2026dsm2input, September 2014 to December 2024), do meet the surveys. `historical.py` runs the Delta reach on them as the experiments do (DWR's historical study unchanged but for its dates, the region's own DSM2 settings, HYDRO and QUAL), a year at a time from 120 days before each year (dsm2.toml's `days_back`: QUAL starts every channel at EC 0), and publishes each year like a cycle: the geometry, each day's `<day>.quality.fdf`, and an `index.json` marked `"run_kind": "historical"`. `compare.py` then pairs the surveys' readings with it exactly as with the live cycles, and reports it as its own kind. From 1 January 2015 to 1 December 2024 the surveys have 102,601 readings in the Delta reach (DJFMP 41,085, EDSM 35,978, 20-mm 7,960, STN 4,412, SLS 3,543, FMWT 2,472, Suisun Marsh 2,401, the Bay Study 3,277, SKT 1,473), about three quarters of them with salinity.

What it is and is not: it scores the Delta's salinity, on DWR's measured boundaries, in the channels and sloughs between the stations, over ten years; it does not score the live forecast's inputs, and not temperature (the historical study runs QUAL for EC only). The Bay's mesh has no historical run (its inputs are the live forecasts), so the Bay's readings stay unpaired. The benchmark is MacWilliams et al. 2016 (ref:macwilliams2016): a 3-D model's surface salinity against 5,542 survey readings (FMWT, STN and the Bay Study), San Pablo Bay through the Delta, over 35 years, with an r squared the owner's search gives as 0.963 (not yet read from the paper's text). `compare.py` gives r squared beside the standard measures for that reason. Theirs is a 3-D model of the whole estuary and ours a 1-D network in the Delta, so the two numbers are compared, not matched.

**The first run, and Clifton Court Forebay (1 Dec 2026).** On the runner it ran 2015 to 2018 (about 530 s a year) and stopped in the 2019 window: HYDRO found Clifton Court Forebay at -7.566 ft NAVD88 at 24:00 on 25 August 2019, below its surveyed bed (-7.546 ft, #123), with Banks pumping 6,855 to 7,358 cfs a day from 23 to 27 August. HYDRO takes the water pumped out of the forebay from the measured exports and the water let in from the recorded gate operations, and the two need not balance: DWR names the forebay drying as an error of its own runs (ref:munger2025). DWR's table held 5,182 acre-ft below the surveyed bed, which took up the difference. Since then every run has the forebay guard (dsm2.toml's `[forebay_guard]`, `fdmr_plugins.dsm2.study.ForebayGuard`): below -4.720 ft, where half the forebay's bed is dry, all 5 gates open to pass at least 12,000 cfs, the gates' design flow (ref:munger2025), and above -1.446 ft DWR's own rules for the gates' height and count act again; a run that stays above -4.720 ft is not changed. The exports are not changed. Each window's `index.json` records the guard's levels, the lowest level the forebay reached and the hours it spent below -4.720 ft. A window made without the guard, or with other guard settings, is run again.

The four years scored so far (2015 to 2018, 10,209 pairs, salinity only), modelled less observed, psu:

| Position | n | Bias | RMSE | r | r² |
| --- | --- | --- | --- | --- | --- |
| surface | 8,766 | -0.18 | 0.71 | 0.946 | 0.896 |
| bottom | 1,081 | -0.05 | 0.43 | 0.925 | 0.855 |
| column | 362 | +0.06 | 0.30 | 0.957 | 0.916 |

By survey at the surface, r² runs from 0.82 (Suisun Marsh, bias -1.42 psu) to 0.962 (STN, 1,786 pairs) and 0.957 (20-mm, 3,310); FMWT 0.948. By area, the west Delta 0.919, the north Delta 0.938, Suisun Marsh 0.822 (bias -1.09 psu) and the central and south Delta 0.623 (fresh water, observed mean 0.18 psu, RMSE 0.08). 27,574 readings went unpaired for lack of temperature in the historical run, and 20,224 had no run of their reach on their day: the Bay's readings, which the historical run (the Delta's alone) does not reach.

## Running it

Built and tested locally (`python/tests/test_survey_wq.py`, a made-up cycle and readings). Wherever the data are (`<data>`, the downloaded sources; `<out>`, a folder outside the repository; a Python with pandas, pyreadr and openpyxl; `<checkout>` this branch):

```
export FDMR_FISH_DATA=<data> FDMR_FISH_OUT=<out>
P=python3
$P -I <checkout>/tools/validation/fish_history/ltmr.py
$P -I <checkout>/tools/validation/fish_history/baystudy.py
$P -I <checkout>/tools/validation/survey_wq/observations.py --since 2026-01-01
```

Then the readings and this tool's code to the runner, and the comparison there (`<sha>` this branch's commit; the runner is CT 705 on the web server):

```
cat <out>/survey_wq_obs.csv.gz | ssh webserver "pct exec 705 -- su fdmr -c 'mkdir -p /srv/fdmr-data/scratch/survey_wq/code && cat > /srv/fdmr-data/scratch/survey_wq/survey_wq_obs.csv.gz'"
git archive <sha> python/fdmr_plugins tools/validation/survey_wq | ssh webserver "pct exec 705 -- su fdmr -c 'tar -x -C /srv/fdmr-data/scratch/survey_wq/code'"
ssh webserver "pct exec 705 -- su fdmr -c 'cd /srv/fdmr-data/scratch/survey_wq/code && nice /home/fdmr/venv/bin/python tools/validation/survey_wq/compare.py /srv/fdmr-data/scratch/survey_wq/survey_wq_obs.csv.gz /srv/fdmr-data/publish/sf-bay-delta /srv/fdmr-data/hindcast/sf-bay-delta --json /srv/fdmr-data/scratch/survey_wq/results.json --pairs /srv/fdmr-data/scratch/survey_wq/pairs.csv'"
ssh webserver "pct exec 705 -- cat /srv/fdmr-data/scratch/survey_wq/results.json" > tools/validation/survey_wq/results.json
python tools/validation_doc.py && python tools/review_data.py
```

It reads the cycles and writes only in its scratch folder; it takes no lock (it reads finished cycles, and a cycle pruned while it runs is only a reading unpaired). Its memory is bounded by keeping at most 32 field files open.

The historical run, on the runner (the experiments' way: from the checkout's `python/`, under the experiments' own lock and nice, in a scratch folder; `<obs>` the readings since 2015, `observations.py --since 2015-01-01`):

```
cd <checkout>/python
systemd-run --unit=fdmr-survey-hist --uid=fdmr --gid=fdmr -p MemoryMax=4500M --setenv=PYTHONPATH=<checkout>/python \
  --working-directory=<checkout>/python /bin/sh -c "/home/fdmr/venv/bin/python ../tools/validation/survey_wq/historical.py \
    ../regions/sf-bay-delta /srv/fdmr-data/scratch/survey_hist/work /srv/fdmr-data/scratch/survey_hist/out \
    --from 2015-01-01 --to 2024-12-01 > /srv/fdmr-data/scratch/survey_hist/run.log 2>&1; \
  /home/fdmr/venv/bin/python ../tools/validation/survey_wq/compare.py <obs> /srv/fdmr-data/scratch/survey_hist/out \
    --json /srv/fdmr-data/scratch/survey_hist/results.json --pairs /srv/fdmr-data/scratch/survey_hist/pairs.csv \
    >> /srv/fdmr-data/scratch/survey_hist/run.log 2>&1"
```

Ten windows of a year (the last of eleven months). Each runs HYDRO and QUAL over about 16 months: the experiments' 18-month runs took 435 s and 140 s on the runner (exp124, 30 Nov 2026), so about 10 minutes, and writing a year's days a few minutes more: about 2 to 3 hours in all, at the experiments' nice. Memory as an experiment's run (they run under `MemoryMax=4500M`). Disk: each window's DSM2 run folder while it runs (a few GB, deleted after), and the published quality days, about 0.6 MB a day (about 2.2 GB for the ten years). A window already published with the same forebay guard is skipped, so it can be stopped and started again; a window whose DSM2 run fails is logged, its run folder kept, and the next window run (the exit status is then 1). Then `results.json` to `tools/validation/survey_wq/results.json` here, and the generated docs.
