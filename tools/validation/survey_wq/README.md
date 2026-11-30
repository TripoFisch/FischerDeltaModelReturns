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

**What overlaps.** The runner keeps the newest 3 published cycles and 2 hindcasts (`fdmr_runner.publish --keep`), each about two weeks of past days: late November 2026. The surveys' readings downloaded end in July 2026 (Suisun Marsh; the Bay Study, FMWT and EDSM end in December 2025). So **today there is no overlap**, and the comparison will say so. It becomes a test as soon as either side reaches the other: the surveys' autumn 2026 data (FMWT runs September to December, the Bay Study and EDSM monthly to weekly) once published, or a longer kept archive of published days. Re-run `observations.py` on newer data with `--since` the runner's first day, and the comparison again.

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
