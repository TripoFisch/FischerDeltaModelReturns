# Virtual gauges: the held-out test (#116)

The region's virtual gauges (`regions/sf-bay-delta/virtual_gauges.toml`, built into `catchments.json` by `tools/catchments.py`) put the storm water of five ungauged catchments into the Mokelumne, the Calaveras, the Cosumnes and Putah Creek where they join, and into the Delta model's boundary flows there. The false-precision test (`tools/validation/storm_inflow`) chose them. The method is `fdmr_plugins.river_routing.runoff`, run by `fdmr_runner.virtual`:

- the NRCS curve-number runoff of each storm's rain (NEH 630 chapter 10, ref:nrcs2004neh630ch10);
- each catchment's curve numbers for dry, average and wet conditions from GCN250 (ref:gcn250);
- the average antecedent condition for every storm. Also tried here, and not used because it did worse: each storm's curve number set by SMAP's root-zone wetness percentile at its start (ref:smap_l4), lognormal in S between the dry and wet conditions' 10 and 90 percent points, as chapter 10 describes the storm-to-storm spread;
- the watershed lag and the triangular unit hydrograph (chapters 15 and 16, ref:nrcs2010neh630ch15, ref:nrcs2007neh630ch16).

Nothing in it is fitted, so every storm is held out. `holdout.py` judges it on rain-fed, unregulated creeks with a USGS gauge at their foot (`catchments.toml`), the kind of land the virtual gauges stand for. Dry Creek near Galt, one of the five, is among them: its gauge reports again from June 2025. Beside it is NOAA's National Water Model (v3.0 retrospective, ref:nwm_retro3), which gives every NHDPlus flowline a flow, for the storms its record covers (to January 2023).

```
python -I tools/validation/virtual_gauges/holdout.py [--cache DIR] [--smap smap.csv]
python -I tools/validation/virtual_gauges/smap_at_storms.py smap.csv     # needs an Earthdata token: run on the runner (29 Nov 2026: 1,202 samples; Black Creek, smaller than a SMAP cell, got none)
```

`holdout.py` prints the tables in `results.md`. Without `--smap`, every storm takes the average condition (ARC II), the method as run; `--smap tools/validation/virtual_gauges/smap_storms.csv` (the runner's samples, kept here) gives the SMAP variant.

## What is compared

For each storm (a run of days with the gauge above its 98th percentile, from a day before to three after): the storm water at the gauge, its daily flow above the least of the three days before, against the method's estimate over the same days from the Weather Service's daily rain over the catchment (ref:nws_precip), and the National Water Model's flow at the catchment's outlet flowline, treated as the gauge is. The figures are the median of estimated over measured, the share of storms within a factor of two, and the median error as a share of the measured. The test for a virtual gauge is that it brings the Delta's inflow nearer than leaving the water out, which is a 100% error every storm.

## The National Water Model, as the virtual gauges now take it (#151)

The virtual gauges take the National Water Model's flow at each catchment's outlet first (`fdmr_runner.virtual`), its storm part above its own least of the 72 hours before, and the curve number only where the model has nothing. `holdout.py` judges that rule on the retrospective's storms. `operational.py` judges the operational analysis on water year 2026's storms, read from NOAA's public archive on Google Cloud a range at a time (each hour's file's metadata and its one flow chunk, about 2.6 MB of 13 MB), both as published and less its nudge: the analysis pulls the flow toward the gauges it assimilates, which an ungauged creek does not have. `forecast.py` judges the 18-hour short-range forecast: it reads the forecasts issued at 00:00 and 12:00 UTC on each storm day since October 2024 and sets their storm water over the next 18 hours against the gauge's, against holding the analysis's storm flow flat, and against leaving the water out.

```
python -I tools/validation/virtual_gauges/operational.py [--cache DIR] [--every 6] [--since 2025-10-01]
python -I tools/validation/virtual_gauges/forecast.py [--cache DIR] [--since 2024-10-01] [--every 3]
```
