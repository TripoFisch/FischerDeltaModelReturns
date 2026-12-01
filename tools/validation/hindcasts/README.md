# Hindcasts of past breaches (#158)

A breach that happened, run on DWR's historical study as the experiments run it, with the breach made as the what-ifs make it, and scored against what was measured and what DWR reported. Defined in `regions/sf-bay-delta/hindcasts.toml`; run by `fdmr_runner.hindcast`.

## The 2004 Jones Tract flood

**What it checks.** The breach model (`fdmr_plugins.dsm2.breach`, the island from `islands.toml`) in a whole-Delta run of June 2004, against:
- the island's fill: 150-200 thousand acre-feet in about three days (ref:dwr2009jonestract);
- DWR's own DSM2 run's daily inflow, 31,600 cfs on the first day (ref:mierzwa2005cwemf);
- about 1 ft of tide inside once full;
- the tides' drop at Rough and Ready Island, Antioch and Bacon Island as it filled (Figs. 1.10-1.12 of ref:dwr2009jonestract);
- salinity at Victoria Canal, Clifton Court, Bacon Island, Rough and Ready Island and Antioch (CDEC, hourly).

**Its scenarios.** DWR's own flood as flows in its inputs (DWR's 2005 DSM2 run, which DWR's input set carries at node 118); no breach; our breach at weir coefficients 0.25, 0.4 (islands.toml's), 0.65 and 1.0; a widening breach; and our breach on our own solver over a shorter window. The lowest misfit among the HYDRO runs is the calibrated coefficient.

**Its inputs.** DWR's input set (ref:dwr2026dsm2input) holds the boundary flows only from October 2006. For 2004 the run takes DWR's own records where the set has them (Martinez's stage and salinity, the rivers' salinity, the gates, the islands' water use, the Jones Tract flows) and the boundary flows from the gauges the live Delta run reads (`regions/sf-bay-delta/hindcasts/jones-tract-2004/boundary.csv`). A series with neither takes DWR's 2007 values for the same days: the North Bay Aqueduct, Contra Costa's three intakes, and the Yolo Bypass's and toe drain's salinity. DWR's null-zone diversions (from 2013) and Sacramento Regional's outfall (not in DWR's file) are nought. The grid is DWR's 2026 grid, not 2004's. DWR's own 2023.01 historical update, which reaches back to 1990, could not be fetched on 1 Dec 2026 (the portal answered 500); when it can, its boundary file could stand in for `boundary.csv`.

To rebuild the inputs and observations (from USGS and CDEC):

```sh
python tools/validation/hindcasts/prepare_jones2004.py regions/sf-bay-delta/hindcasts/jones-tract-2004
```

## Running it on the runner

Each scenario is one HYDRO and one QUAL run from 1 January to 16 July 2004 (198 days): by the experiments' rates (HYDRO 0.8-0.9 s a simulated day, QUAL 0.25 s; `docs/run-times.md`) about 3 minutes and 1 minute, plus the build, so about 5 minutes. Seven HYDRO scenarios take about 35 minutes; the run on our own solver (10 May to 16 July, 68 days) about 3 minutes more. Memory: HYDRO and QUAL each well under 1.5 GB; our solver keeps the whole window's water in memory, about 0.05 GB a simulated day (#126's runs: 1.14 GB for 21 days, 5.4 GB for 120 days), so about 3-3.5 GB for its 68 days, under the 4.5 GB bar beside the cycles. It takes the experiments' lock and gives way to the cycles.

As `fdmr`, from a checkout of the branch (the live tree's installed code is not the branch's):

```sh
cd <checkout>/python && PYTHONPATH=<checkout>/python FDMR_DATA=/srv/fdmr-data \
  systemd-run --unit=fdmr-hindcast158 --uid=fdmr --gid=fdmr -p MemoryMax=4.5G -p Nice=15 \
  -E PYTHONPATH=<checkout>/python -E FDMR_DATA=/srv/fdmr-data --working-directory=<checkout>/python \
  /home/fdmr/venv/bin/python -m fdmr_runner.hindcast ../regions/sf-bay-delta \
  /srv/fdmr-data/scratch/hindcast158 /srv/fdmr-data/scratch/hindcast158/out
```

Results: `out/jones-tract-2004.json` (every score) and `out/jones-tract-2004.md` (a table). Rescoring without running DSM2 again: add `--rescore`. One scenario only: `--scenario breach-0.4`.
