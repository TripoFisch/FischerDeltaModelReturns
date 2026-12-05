# The Bay's layers against USGS's cruise profiles (#122)

The Bay publishes its temperature and salinity in three layers, the top, middle and bottom thirds of the depth (`regions/sf-bay-delta/bay.toml` [layers], which gives the reason for the scheme), as well as depth-averaged. Each layer is made from NOAA's 20 even sigma layers by conservative remapping (`fdmr_plugins.layers`, the maths register's `conservative-overlap`; Jones 1999, ref:jones1999). `compare.py` judges them against USGS's water-quality cruises (ref:usgs_sfbay_wq): CTD profiles in 1 m bins at fixed stations from the South Bay to Rio Vista (positions: ref:usgs_sfbay_stations, in `stations.csv`).

## What overlaps

- **What the runner holds does not overlap a cruise.** The Bay step keeps NOAA's hours for the last 14 days (from 13 Nov 2026), and a year of currents only (no temperature or salinity) for its extension. USGS's latest cruise in its database is 27 Aug 2026.
- **So the nearest honest comparison is NOAA's own archive.** For every cast at a station within 1 km of a node of the Bay's mesh, NOAA's nowcast for the nearest hour (so within 30 minutes) is fetched from NOAA's archive and put through the same code as the Bay step (`fdmr_plugins.fvcom.fields.layers_of`). NOAA's archive of these files begins in November 2024. That leaves **27 cruises, 21 Jan 2025 to 27 Aug 2026: 743 casts at 36 stations, 190 hours**. The 2024 cruises fall before the archive.
- **The cast is put into the same thirds by the same law**, against the depth at the station: NOAA's still depth at its nearest node plus that hour's water level (median 14.0 m). A cast runs from 0.5 m below the surface to a median 1.0 m above NOAA's bed, so each layer takes the mean of the part of it the cast covers ("fracarea", ref:scrip_guide). In 32 casts the profile does not reach the bed third.
- **This is NOAA's salinity before the station correction.** The runner's store does not hold the stations' readings for these dates, so the correction cannot be made again for them. It adds the same amount to every layer (`fdmr_plugins.fvcom.correct.station_correction`), except where that would take a layer below zero salinity, where it reduces the stratification just enough (`fdmr_plugins.layers.keep_above`). So it changes the absolute values below, but not the stratification (the surface less the bed, the part the layers add), other than to weaken it where the corrected water is nearly fresh. The corrected depth mean is judged every cycle against stations left out of the correction (the Bay's `quality_correction`, check.html).
- **Nothing was tuned.** The scheme was fixed before this comparison, and nothing here changed it.

## Stratification: the surface third less the bed third

Negative is fresher (or, for temperature, cooler) at the surface. The misfit is measured less modelled.

| Part of the Bay | Casts | Salinity measured (psu) | Published (psu) | RMS difference (psu) | Correlation | Temperature measured (°C) | Published (°C) | RMS difference (°C) | Correlation |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| All | 711 | -1.80 | -0.68 | 3.47 | 0.09 | 0.19 | 0.11 | 0.49 | 0.46 |
| North (stations 649 to 15: Suisun Bay to San Pablo Bay) | 245 | -2.89 | -0.69 | 4.95 | -0.10 | 0.15 | 0.10 | 0.53 | 0.24 |
| Central (16 to 22) | 138 | -2.59 | -1.10 | 3.87 | 0.23 | 0.46 | 0.34 | 0.64 | 0.58 |
| South (23 to 36) | 328 | -0.65 | -0.49 | 1.20 | 0.41 | 0.10 | 0.01 | 0.37 | 0.30 |

## Salinity in each layer (psu, before the station correction)

| Part of the Bay | Layer | Casts | Measured | NOAA, published layer | Mean misfit | RMS misfit |
| --- | --- | --- | --- | --- | --- | --- |
| All | surface | 743 | 20.51 | 23.33 | -2.82 | 10.68 |
| All | bed | 711 | 22.13 | 24.24 | -2.11 | 9.62 |
| All | depth mean | 743 | 21.41 | 23.71 | -2.30 | 9.97 |
| North | surface | 245 | 9.66 | 20.98 | -11.32 | 16.87 |
| North | bed | 245 | 12.55 | 21.67 | -9.12 | 15.20 |
| Central | surface | 138 | 26.64 | 28.25 | -1.60 | 5.68 |
| Central | bed | 138 | 29.23 | 29.34 | -0.12 | 2.90 |
| South | surface | 360 | 25.54 | 23.05 | 2.49 | 5.41 |
| South | bed | 328 | 26.30 | 24.01 | 2.29 | 4.94 |

## What it shows

- **NOAA's Bay is too weakly stratified.** Over all casts its surface-to-bed salinity difference is about 40% of the measured (-0.68 against -1.80 psu), and it barely follows the measured from cast to cast (correlation 0.09). The published layers carry this: the station correction moves the layers together and cannot add stratification. Where it takes NOAA's too-salty water down to nearly fresh (Suisun Bay, by up to 15 psu), it weakens it further, so that no layer goes below zero.
- **It is worst where and when river water should lie on top.** In the North and Central Bay, in wet months, a cruise's casts measured a mean difference of -7 to -14 psu (19 Feb 2025, 12 Jan and 11 Mar 2026), against -0.2 to -2.7 psu in NOAA. On those days NOAA's North Bay was itself nearly sea water (31.9 psu on 12 Jan 2026 against 10.0 measured, at the depth mean), so it had no fresh water to lay on top. This is NOAA's depth-mean salinity problem (issue #6), which the station correction addresses in the depth mean.
- **Where little river water reaches, NOAA's stratification is about right.** In the South Bay it is -0.49 against -0.65 psu (RMS 1.2 psu, correlation 0.41). Temperature's stratification is small everywhere; NOAA's has the right sign and about 60% of its size.
- **The coarse mesh changes nothing here.** The same thirds at NOAA's own nearest fine node agree with the published node's within 0.1 psu in every row (`fine` in the output), so the differences are NOAA's, not the coarsening's.
- **So the viewer's layer choice shows NOAA's stratification, corrected as a whole to the stations.** It is a fair picture of the South and Central Bay. In the North Bay it understates how much fresher the surface is, most in wet months.

## Running it

On the runner, with a checkout's `python/` on the path (reads the Bay step's work folder, writes nothing there):

```
PYTHONPATH=<checkout>/python nice python tools/validation/bay_layers/compare.py \
    /srv/fdmr-data/bay/sf-bay-delta regions/sf-bay-delta <cache dir> --json <cache dir>/result.json
```

The first run fetches the cruise data (about 2 MB a year) and, for each cast's hour, NOAA's temperature, salinity and water level (about 9 MB an hour, 1.7 GB in all), keeping them in the cache folder. Run 28 Nov 2026.
