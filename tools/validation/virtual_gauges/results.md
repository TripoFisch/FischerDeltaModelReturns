# Virtual gauges: the held-out test (#116, #151, 29 Nov 2026)

## Now: the National Water Model first (#151)

The virtual gauges now take the National Water Model's flow at each catchment's outlet flowline first, through the NWPS: its analysis, then its 18-hour forecast. They take its **storm part only**, each hour's flow above its own least of the 72 hours before (`runoff.storm_part`), because its base flow can be far off a small creek's: on 29 Nov 2026 it gave Dry Creek 18 cfs against the gauge's 0.2. Where it has nothing, before its first fetch and past its 18 hours, the curve number below takes over, joined over a day. Judged on held-out storms with nothing set from them:

| | Storms | Median, model over measured | Within ×2 | Median error | Nearer than leaving it out |
| --- | --- | --- | --- | --- | --- |
| Retrospective v3.0 (no gauges assimilated), storm part as the gauges take it, water years 2017 to January 2023 | 65 | 0.82 | 78% | 38% | 98% |
| Operational analysis, water year 2026, as published (nudged toward the gauges it assimilates) | 19 | 0.93 | 95% | 14% | 100% |
| The same, less its nudge: the model's own flow, as at an ungauged creek | 19 | 0.92 | 95% | 16% | 100% |
| The curve number alone, for comparison (below) | 130 | 1.46 | 62% | 62% | 69% |

- **The storm-part rule costs nothing.** On the retrospective's storms the rule gives a median error of 38%, the same as the storm water measured above a fixed pre-storm base (below), and it removes the model's base flow between storms.
- **The live analysis is better still.** The five virtual catchments have no gauge for the model to assimilate, so the fair figure is its flow less its nudge. That changes little: 16% median error over this past winter's 19 storms. At Dry Creek near Galt, which the model does not assimilate (its nudge is zero), it is 0.80 times the measured over the four storms, median error 54%: low in the first storm of the season (0.85 hm³ against 5.12) and within a third in the next two.
- **The 18-hour forecast is worth carrying, and it is the weakest link.** It was judged on 338 forecast issues: 00:00 and 12:00 UTC on each storm day since October 2024 (`forecast.py`, tables at the end). Over the 18 hours after each issue it gives 0.74 of the measured storm water by volume, with an error of 49% of it. Holding the analysis's storm flow at the issue for the 18 hours gives an error of 51%; leaving the water out, 100%. In the quarter of issues with the most water to come, it is nearer than leaving it out every time: median 0.71 of the measured, error 35%, and nearer than holding in 63%. Issue by issue it is wide: 47% are within ×2. Dry Creek near Galt, which the model does not assimilate, gives 1.03, 42% and 67%. At Arcade Creek it gives 2.7 times the measured storm water, at Michigan Bar a quarter to a third. **Matching the forecast to the analysis where they join does not help where it matters (#166, below):** at an ungauged creek the forecast's first hour already meets the analysis (0.95–1.01 of it at every test creek), so the 18-hour misses are the forecast's own, not a step at the join. The live rule is unchanged. These are 18-hour windows, not whole storms, so the figures do not compare with the analysis's above.

`python -I tools/validation/virtual_gauges/operational.py` and `forecast.py` read the operational archive (gs://national-water-model, public) a range at a time; their tables are at the end.

## Before: the curve number alone (#116)

`python -I tools/validation/virtual_gauges/holdout.py` on eight gauged, unregulated, rain-fed creeks, water years 2017 to 2026: 130 storms, none of which set anything in the method. The National Water Model's v3.0 retrospective, forced like ours by observed rain, covers the 65 storms before February 2023. A storm's water is the gauge's daily flow above its pre-storm base, summed over the storm.

### What it found

- **The virtual gauges bring the Delta's inflow nearer than leaving the water out, but not by much, and they run high.** In 69% of the storms the estimate is nearer the measured storm water than nothing (which is a 100% error every storm). Its median error is 62%, and its median is 1.46 times the measured. It is worst where it was most needed to be right: Dry Creek near Galt, the Mokelumne's own virtual catchment, is 3.7 times over in the four storms its gauge has reported since June 2025. Del Puerto Creek (2.7) and urban Arcade Creek (2.0) also run high. The Coast Range creeks and Black Creek, beside the Calaveras, come within a third to a half (median error).
- **SMAP's wetness made it worse.** Setting each storm's curve number from SMAP's root-zone wetness percentile, between GCN250's dry and wet curve numbers, raised the median to 1.62 and the median error to 70%. Most storms come on ground SMAP calls wetter than usual for the time of year, which moves the curve number up where it was already too high. So the runner uses the average condition (ARC II) alone. SMAP's wetness is not used.
- **NOAA's National Water Model does much better.** On its 65 storms its median is 1.00, 82% within a factor of two, median error 38%, nearer than nothing in 98% of them. Ours on the same storms: 1.64, 63%, 70%, and 68%. Ours is the nearer of the two in only 22% of them.

**Then (#116):** the curve-number virtual gauges went live as estimates, because they beat leaving the water out in most storms. **Recommended then, and done since (#151):** take the virtual gauges' storm flow from the National Water Model's operational analysis and forecasts (NOAA's National Water Prediction Service gives both for any NHDPlus flowline, by its COMID), keeping this method as the fallback where it has none. Two things to settle there first:
- The model's own base flow can be far off a small creek's: on 29 Nov 2026 it gave Dry Creek 18 cfs against the gauge's 0.2. Its storm flow above its own pre-storm base, as tested here, would be the safer part to add.
- Its forecast is not its retrospective, so it needs judging the same way, on storms it forecast. (Done: `operational.py` for the analysis, `forecast.py` for the 18-hour forecast.)

## Each catchment: the curve number at the average condition (now the fallback)

| Catchment | Area (km²) | CN dry / average / wet | Lag (h) | Storms | Estimated over measured, median | Within a factor of two | Median error | NWM: storms | over measured | within ×2 | median error | Ours on those storms: storms | over measured | within ×2 | median error |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| Dry Creek near Galt (the Mokelumne's virtual gauge, gauged again from June 2025) | 843 | 59 / 77 / 89 | 7.9 | 4 | 3.72 | 0% | 272% | 0 | - | - | - | 0 | - | - | - |
| Black Creek near Copperopolis (Sierra foothills, beside the Calaveras) | 38 | 58 / 76 / 89 | 1.6 | 19 | 0.82 | 68% | 36% | 10 | 1.34 | 90% | 47% | 10 | 0.99 | 60% | 50% |
| Del Puerto Creek near Patterson (the San Joaquin's west side) | 190 | 60 / 78 / 90 | 2.9 | 10 | 2.74 | 40% | 174% | 4 | 0.39 | 25% | 61% | 4 | 1.91 | 50% | 91% |
| Arcade Creek near Del Paso Heights (valley floor, mostly urban) | 98 | 74 / 87 / 95 | 6.7 | 31 | 2.00 | 48% | 100% | 19 | 1.53 | 100% | 53% | 19 | 1.92 | 53% | 92% |
| Cosumnes River at Michigan Bar (foothills to the Sierra, unregulated) | 1384 | 53 / 72 / 86 | 9.0 | 12 | 1.36 | 75% | 36% | 8 | 0.85 | 75% | 20% | 8 | 1.36 | 75% | 36% |
| Arroyo Hondo near San Jose (interior Coast Range) | 200 | 58 / 76 / 88 | 3.1 | 19 | 0.87 | 74% | 33% | 9 | 0.66 | 67% | 34% | 9 | 0.92 | 67% | 33% |
| Napa River near Napa (Coast Range) | 573 | 57 / 75 / 88 | 4.6 | 17 | 1.51 | 76% | 51% | 7 | 0.92 | 71% | 8% | 7 | 1.52 | 71% | 52% |
| Alameda Creek above the diversion dam near Sunol (interior Coast Range) | 87 | 58 / 76 / 89 | 1.9 | 18 | 0.64 | 72% | 41% | 8 | 0.79 | 88% | 21% | 8 | 0.64 | 75% | 39% |
| All |  |  |  | 130 | 1.46 | 62% | 62% | 65 | 1.00 | 82% | 38% | 65 | 1.64 | 63% | 70% |

Closer to the measured storm water than leaving it out: the estimate in 69% of 130 storms; the National Water Model in 98% of 65; the estimate on the same storms in 68% of 65. The estimate is nearer than the National Water Model in 22% of those.

| Catchment | Storm (its first day over the percentile) | Days | Measured (hm³) | Estimated (hm³) | NWM (hm³) | Wetness percentile at its start |
| --- | --- | --- | --- | --- | --- | --- |
| Dry Creek near Galt | 25 Dec 2025 | 5 | 5.12 | 36.09 | - | - |
| Dry Creek near Galt | 04 Jan 2026 | 7 | 15.15 | 37.20 | - | - |
| Dry Creek near Galt | 16 Feb 2026 | 10 | 24.63 | 49.40 | - | - |
| Dry Creek near Galt | 22 Apr 2026 | 5 | 2.32 | 11.54 | - | - |
| Black Creek near Copperopolis | 20 Jan 2017 | 8 | 2.12 | 1.46 | 2.29 | - |
| Black Creek near Copperopolis | 06 Feb 2017 | 10 | 5.60 | 2.34 | 3.34 | - |
| Black Creek near Copperopolis | 20 Feb 2017 | 7 | 3.56 | 0.87 | 1.99 | - |
| Black Creek near Copperopolis | 22 Mar 2018 | 5 | 0.50 | 0.39 | 0.88 | - |
| Black Creek near Copperopolis | 07 Apr 2018 | 5 | 0.34 | 0.40 | 0.48 | - |
| Black Creek near Copperopolis | 29 Nov 2018 | 5 | 0.66 | 1.25 | 0.33 | - |
| Black Creek near Copperopolis | 28 Jan 2021 | 6 | 0.74 | 3.59 | 1.38 | - |
| Black Creek near Copperopolis | 30 Dec 2022 | 7 | 2.86 | 4.04 | 4.89 | - |
| Black Creek near Copperopolis | 09 Jan 2023 | 6 | 1.91 | 1.58 | 2.47 | - |
| Black Creek near Copperopolis | 16 Jan 2023 | 5 | 0.37 | 3.00 | 2.55 | - |
| Black Creek near Copperopolis | 27 Feb 2023 | 7 | 1.79 | 2.45 | - | - |
| Black Creek near Copperopolis | 09 Mar 2023 | 11 | 6.49 | 4.15 | - | - |
| Black Creek near Copperopolis | 19 Feb 2024 | 5 | 0.74 | 0.62 | - | - |
| Black Creek near Copperopolis | 13 Feb 2025 | 6 | 1.19 | 0.78 | - | - |
| Black Creek near Copperopolis | 17 Mar 2025 | 5 | 0.49 | 0.09 | - | - |
| Black Creek near Copperopolis | 16 Nov 2025 | 6 | 1.25 | 4.58 | - | - |
| Black Creek near Copperopolis | 24 Dec 2025 | 6 | 1.49 | 1.18 | - | - |
| Black Creek near Copperopolis | 01 Jan 2026 | 9 | 2.37 | 1.62 | - | - |
| Black Creek near Copperopolis | 16 Feb 2026 | 8 | 2.56 | 2.80 | - | - |
| Del Puerto Creek near Patterson | 19 Jan 2017 | 11 | 5.21 | 8.54 | 2.48 | - |
| Del Puerto Creek near Patterson | 07 Feb 2017 | 25 | 10.91 | 19.40 | 11.03 | - |
| Del Puerto Creek near Patterson | 26 Dec 2021 | 5 | 0.79 | 4.72 | 0.00 | - |
| Del Puerto Creek near Patterson | 31 Dec 2022 | 27 | 13.74 | 27.99 | 4.04 | - |
| Del Puerto Creek near Patterson | 01 Mar 2023 | 5 | 0.40 | 2.39 | - | - |
| Del Puerto Creek near Patterson | 10 Mar 2023 | 10 | 2.10 | 7.20 | - | - |
| Del Puerto Creek near Patterson | 21 Mar 2023 | 8 | 1.01 | 1.24 | - | - |
| Del Puerto Creek near Patterson | 29 Mar 2023 | 5 | 0.11 | 0.15 | - | - |
| Del Puerto Creek near Patterson | 22 Jan 2024 | 5 | 0.60 | 4.25 | - | - |
| Del Puerto Creek near Patterson | 04 Feb 2024 | 9 | 3.13 | 11.98 | - | - |
| Arcade Creek near Del Paso Heights | 06 Feb 2017 | 8 | 3.97 | 7.62 | 6.07 | - |
| Arcade Creek near Del Paso Heights | 20 Feb 2017 | 6 | 2.39 | 5.15 | 2.98 | - |
| Arcade Creek near Del Paso Heights | 07 Apr 2017 | 6 | 1.59 | 3.48 | 2.98 | - |
| Arcade Creek near Del Paso Heights | 16 Nov 2017 | 5 | 1.06 | 2.37 | 0.80 | - |
| Arcade Creek near Del Paso Heights | 08 Jan 2018 | 6 | 2.92 | 5.57 | 4.04 | - |
| Arcade Creek near Del Paso Heights | 01 Mar 2018 | 5 | 1.40 | 2.38 | 2.10 | - |
| Arcade Creek near Del Paso Heights | 16 Mar 2018 | 5 | 1.05 | 2.16 | 1.33 | - |
| Arcade Creek near Del Paso Heights | 21 Mar 2018 | 6 | 1.85 | 2.35 | 2.54 | - |
| Arcade Creek near Del Paso Heights | 06 Apr 2018 | 5 | 1.49 | 2.20 | 2.27 | - |
| Arcade Creek near Del Paso Heights | 29 Nov 2018 | 5 | 0.96 | 1.94 | 1.39 | - |
| Arcade Creek near Del Paso Heights | 17 Dec 2018 | 5 | 1.03 | 1.69 | 1.70 | - |
| Arcade Creek near Del Paso Heights | 28 Jan 2021 | 5 | 1.60 | 3.48 | 2.46 | - |
| Arcade Creek near Del Paso Heights | 24 Oct 2021 | 6 | 5.70 | 16.48 | 8.47 | - |
| Arcade Creek near Del Paso Heights | 13 Dec 2021 | 6 | 2.89 | 6.38 | 4.56 | - |
| Arcade Creek near Del Paso Heights | 23 Dec 2021 | 9 | 3.98 | 6.15 | 5.23 | - |
| Arcade Creek near Del Paso Heights | 04 Dec 2022 | 5 | 1.52 | 3.23 | 2.44 | - |
| Arcade Creek near Del Paso Heights | 10 Dec 2022 | 5 | 1.38 | 2.35 | 2.33 | - |
| Arcade Creek near Del Paso Heights | 27 Dec 2022 | 18 | 10.61 | 18.14 | 18.76 | - |
| Arcade Creek near Del Paso Heights | 14 Jan 2023 | 5 | 1.95 | 3.66 | 3.31 | - |
| Arcade Creek near Del Paso Heights | 10 Mar 2023 | 9 | 2.30 | 4.12 | - | - |
| Arcade Creek near Del Paso Heights | 05 Feb 2024 | 5 | 1.82 | 3.81 | - | - |
| Arcade Creek near Del Paso Heights | 19 Feb 2024 | 5 | 1.93 | 3.73 | - | - |
| Arcade Creek near Del Paso Heights | 22 Nov 2024 | 6 | 2.42 | 6.18 | - | - |
| Arcade Creek near Del Paso Heights | 14 Dec 2024 | 5 | 1.73 | 3.45 | - | - |
| Arcade Creek near Del Paso Heights | 04 Feb 2025 | 6 | 2.54 | 5.04 | - | - |
| Arcade Creek near Del Paso Heights | 13 Feb 2025 | 5 | 1.22 | 1.68 | - | - |
| Arcade Creek near Del Paso Heights | 13 Nov 2025 | 5 | 1.50 | 2.40 | - | - |
| Arcade Creek near Del Paso Heights | 25 Dec 2025 | 6 | 1.69 | 4.27 | - | - |
| Arcade Creek near Del Paso Heights | 04 Jan 2026 | 5 | 2.13 | 5.12 | - | - |
| Arcade Creek near Del Paso Heights | 16 Feb 2026 | 6 | 2.72 | 6.05 | - | - |
| Arcade Creek near Del Paso Heights | 21 Apr 2026 | 5 | 1.45 | 3.66 | - | - |
| Cosumnes River at Michigan Bar | 19 Jan 2017 | 9 | 56.44 | 112.82 | 51.00 | - |
| Cosumnes River at Michigan Bar | 06 Feb 2017 | 12 | 296.67 | 261.62 | 238.79 | - |
| Cosumnes River at Michigan Bar | 20 Feb 2017 | 9 | 81.45 | 111.16 | 76.96 | - |
| Cosumnes River at Michigan Bar | 14 Mar 2018 | 7 | 44.84 | 95.39 | 14.41 | - |
| Cosumnes River at Michigan Bar | 22 Mar 2018 | 6 | 56.22 | 60.79 | 67.03 | - |
| Cosumnes River at Michigan Bar | 07 Apr 2018 | 5 | 24.25 | 26.93 | 29.39 | - |
| Cosumnes River at Michigan Bar | 25 Oct 2021 | 5 | 25.83 | 237.51 | 9.34 | - |
| Cosumnes River at Michigan Bar | 30 Dec 2022 | 24 | 473.68 | 641.35 | 362.62 | - |
| Cosumnes River at Michigan Bar | 10 Mar 2023 | 15 | 196.19 | 177.20 | - | - |
| Cosumnes River at Michigan Bar | 02 Mar 2024 | 5 | 38.03 | 84.56 | - | - |
| Cosumnes River at Michigan Bar | 13 Feb 2025 | 6 | 41.84 | 52.94 | - | - |
| Cosumnes River at Michigan Bar | 04 Jan 2026 | 6 | 42.86 | 83.69 | - | - |
| Arroyo Hondo near San Jose | 20 Jan 2017 | 9 | 14.59 | 9.31 | 13.85 | - |
| Arroyo Hondo near San Jose | 07 Feb 2017 | 9 | 14.15 | 12.98 | 15.03 | - |
| Arroyo Hondo near San Jose | 17 Feb 2017 | 10 | 17.13 | 13.25 | 14.96 | - |
| Arroyo Hondo near San Jose | 28 Jan 2021 | 5 | 2.80 | 13.01 | 1.80 | - |
| Arroyo Hondo near San Jose | 25 Oct 2021 | 5 | 2.07 | 7.57 | 0.19 | - |
| Arroyo Hondo near San Jose | 14 Dec 2021 | 5 | 2.83 | 6.33 | 0.03 | - |
| Arroyo Hondo near San Jose | 23 Dec 2021 | 9 | 11.55 | 10.01 | 7.60 | - |
| Arroyo Hondo near San Jose | 10 Dec 2022 | 6 | 5.47 | 6.37 | 1.71 | - |
| Arroyo Hondo near San Jose | 30 Dec 2022 | 23 | 65.73 | 43.99 | 62.05 | - |
| Arroyo Hondo near San Jose | 28 Feb 2023 | 6 | 6.82 | 5.14 | - | - |
| Arroyo Hondo near San Jose | 10 Mar 2023 | 10 | 9.50 | 5.24 | - | - |
| Arroyo Hondo near San Jose | 22 Mar 2023 | 6 | 6.59 | 1.85 | - | - |
| Arroyo Hondo near San Jose | 22 Jan 2024 | 5 | 4.30 | 5.56 | - | - |
| Arroyo Hondo near San Jose | 04 Feb 2024 | 7 | 11.01 | 13.66 | - | - |
| Arroyo Hondo near San Jose | 02 Mar 2024 | 5 | 4.56 | 2.29 | - | - |
| Arroyo Hondo near San Jose | 13 Feb 2025 | 6 | 10.19 | 7.39 | - | - |
| Arroyo Hondo near San Jose | 18 Mar 2025 | 5 | 1.61 | 0.11 | - | - |
| Arroyo Hondo near San Jose | 04 Jan 2026 | 5 | 3.44 | 5.15 | - | - |
| Arroyo Hondo near San Jose | 17 Feb 2026 | 7 | 8.32 | 9.02 | - | - |
| Napa River near Napa | 19 Jan 2017 | 10 | 52.61 | 59.87 | 53.73 | - |
| Napa River near Napa | 06 Feb 2017 | 10 | 86.68 | 112.08 | 79.32 | - |
| Napa River near Napa | 18 Feb 2017 | 9 | 42.17 | 55.97 | 42.50 | - |
| Napa River near Napa | 22 Mar 2018 | 5 | 9.27 | 18.31 | 6.74 | - |
| Napa River near Napa | 24 Oct 2021 | 6 | 17.44 | 127.33 | 2.15 | - |
| Napa River near Napa | 31 Dec 2022 | 5 | 9.78 | 37.94 | 3.87 | - |
| Napa River near Napa | 05 Jan 2023 | 16 | 99.02 | 150.80 | 91.54 | - |
| Napa River near Napa | 10 Mar 2023 | 10 | 55.26 | 83.32 | - | - |
| Napa River near Napa | 22 Mar 2023 | 5 | 11.66 | 14.25 | - | - |
| Napa River near Napa | 22 Jan 2024 | 5 | 12.75 | 22.34 | - | - |
| Napa River near Napa | 04 Feb 2024 | 6 | 27.64 | 41.62 | - | - |
| Napa River near Napa | 19 Feb 2024 | 6 | 28.48 | 25.11 | - | - |
| Napa River near Napa | 21 Nov 2024 | 7 | 35.40 | 140.84 | - | - |
| Napa River near Napa | 14 Dec 2024 | 5 | 17.02 | 24.53 | - | - |
| Napa River near Napa | 04 Feb 2025 | 8 | 61.29 | 73.75 | - | - |
| Napa River near Napa | 13 Feb 2025 | 6 | 17.27 | 16.93 | - | - |
| Napa River near Napa | 03 Jan 2026 | 8 | 23.83 | 48.96 | - | - |
| Alameda Creek above the diversion dam near Sunol | 20 Jan 2017 | 9 | 6.08 | 3.57 | 6.43 | - |
| Alameda Creek above the diversion dam near Sunol | 07 Feb 2017 | 9 | 7.48 | 4.71 | 5.76 | - |
| Alameda Creek above the diversion dam near Sunol | 17 Feb 2017 | 11 | 8.88 | 4.79 | 7.13 | - |
| Alameda Creek above the diversion dam near Sunol | 22 Mar 2018 | 5 | 1.15 | 0.22 | 1.15 | - |
| Alameda Creek above the diversion dam near Sunol | 28 Jan 2021 | 5 | 0.86 | 4.27 | 0.60 | - |
| Alameda Creek above the diversion dam near Sunol | 23 Dec 2021 | 9 | 5.51 | 3.60 | 3.89 | - |
| Alameda Creek above the diversion dam near Sunol | 11 Dec 2022 | 5 | 1.77 | 2.16 | 0.51 | - |
| Alameda Creek above the diversion dam near Sunol | 27 Dec 2022 | 26 | 27.72 | 18.17 | 25.18 | - |
| Alameda Creek above the diversion dam near Sunol | 28 Feb 2023 | 6 | 2.70 | 2.15 | - | - |
| Alameda Creek above the diversion dam near Sunol | 10 Mar 2023 | 9 | 5.29 | 3.14 | - | - |
| Alameda Creek above the diversion dam near Sunol | 21 Mar 2023 | 7 | 2.02 | 0.53 | - | - |
| Alameda Creek above the diversion dam near Sunol | 22 Jan 2024 | 5 | 2.38 | 2.54 | - | - |
| Alameda Creek above the diversion dam near Sunol | 04 Feb 2024 | 6 | 4.17 | 2.99 | - | - |
| Alameda Creek above the diversion dam near Sunol | 02 Mar 2024 | 5 | 2.14 | 0.73 | - | - |
| Alameda Creek above the diversion dam near Sunol | 13 Feb 2025 | 6 | 5.37 | 2.73 | - | - |
| Alameda Creek above the diversion dam near Sunol | 17 Mar 2025 | 6 | 0.46 | 0.11 | - | - |
| Alameda Creek above the diversion dam near Sunol | 04 Jan 2026 | 5 | 1.38 | 2.14 | - | - |
| Alameda Creek above the diversion dam near Sunol | 17 Feb 2026 | 7 | 3.09 | 3.79 | - | - |

## With SMAP's wetness setting each storm's curve number (tried, not used)

| Catchment | Area (km²) | CN dry / average / wet | Lag (h) | Storms | Estimated over measured, median | Within a factor of two | Median error | NWM: storms | over measured | within ×2 | median error | Ours on those storms: storms | over measured | within ×2 | median error |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| Dry Creek near Galt (the Mokelumne's virtual gauge, gauged again from June 2025) | 843 | 59 / 77 / 89 | 7.9 | 4 | 4.18 | 25% | 318% | 0 | - | - | - | 0 | - | - | - |
| Black Creek near Copperopolis (Sierra foothills, beside the Calaveras) | 38 | 58 / 76 / 89 | 1.6 | 19 | 0.82 | 68% | 36% | 10 | 1.34 | 90% | 47% | 10 | 0.99 | 60% | 50% |
| Del Puerto Creek near Patterson (the San Joaquin's west side) | 190 | 60 / 78 / 90 | 2.9 | 10 | 5.45 | 0% | 445% | 4 | 0.39 | 25% | 61% | 4 | 3.10 | 0% | 210% |
| Arcade Creek near Del Paso Heights (valley floor, mostly urban) | 98 | 74 / 87 / 95 | 6.7 | 31 | 2.07 | 42% | 107% | 19 | 1.53 | 100% | 53% | 19 | 2.06 | 47% | 106% |
| Cosumnes River at Michigan Bar (foothills to the Sierra, unregulated) | 1384 | 53 / 72 / 86 | 9.0 | 12 | 1.78 | 58% | 78% | 8 | 0.85 | 75% | 20% | 8 | 1.75 | 62% | 75% |
| Arroyo Hondo near San Jose (interior Coast Range) | 200 | 58 / 76 / 88 | 3.1 | 19 | 1.17 | 79% | 21% | 9 | 0.66 | 67% | 34% | 9 | 1.31 | 67% | 31% |
| Napa River near Napa (Coast Range) | 573 | 57 / 75 / 88 | 4.6 | 17 | 1.74 | 65% | 74% | 7 | 0.92 | 71% | 8% | 7 | 1.60 | 71% | 60% |
| Alameda Creek above the diversion dam near Sunol (interior Coast Range) | 87 | 58 / 76 / 89 | 1.9 | 18 | 0.94 | 78% | 10% | 8 | 0.79 | 88% | 21% | 8 | 0.95 | 75% | 12% |
| All |  |  |  | 130 | 1.62 | 57% | 70% | 65 | 1.00 | 82% | 38% | 65 | 1.63 | 57% | 76% |


Closer to the measured storm water than leaving it out: the estimate in 62% of 130 storms; the National Water Model in 98% of 65; the estimate on the same storms in 62% of 65. The estimate is nearer than the National Water Model in 28% of those.
With the average condition only (no SMAP): | 130 | 1.46 | 62% | 62% | closer than leaving it out in 69% of 130 storms.

## The National Water Model's storm part: its flow above its own least of the 72 hours before (#151)

| Catchment | Storms | Over measured, median | Within ×2 | Median error | Nearer than leaving it out |
| --- | --- | --- | --- | --- | --- |
| Black Creek near Copperopolis (Sierra foothills, beside the Calaveras) | 10 | 1.37 | 90% | 46% | 90% of 10 |
| Del Puerto Creek near Patterson (the San Joaquin's west side) | 4 | 0.26 | 25% | 74% | 100% of 4 |
| Arcade Creek near Del Paso Heights (valley floor, mostly urban) | 19 | 1.34 | 100% | 34% | 100% of 19 |
| Cosumnes River at Michigan Bar (foothills to the Sierra, unregulated) | 8 | 0.63 | 62% | 37% | 100% of 8 |
| Arroyo Hondo near San Jose (interior Coast Range) | 9 | 0.60 | 56% | 40% | 100% of 9 |
| Napa River near Napa (Coast Range) | 7 | 0.63 | 71% | 37% | 100% of 7 |
| Alameda Creek above the diversion dam near Sunol (interior Coast Range) | 8 | 0.77 | 88% | 23% | 100% of 8 |
| All | 65 | 0.82 | 78% | 38% | 98% of 65 |

## The operational National Water Model, water year 2026 (operational.py)

As the analysis gives it (nudged toward the gauges it assimilates)

| Catchment | Storms | Over measured, median | Within ×2 | Median error | Nearer than leaving it out |
| --- | --- | --- | --- | --- | --- |
| Dry Creek near Galt (the Mokelumne's virtual gauge, gauged again from June 2025) | 4 | 0.80 | 75% | 54% | 100% |
| Black Creek near Copperopolis (Sierra foothills, beside the Calaveras) | 4 | 0.96 | 100% | 4% | 100% |
| Arcade Creek near Del Paso Heights (valley floor, mostly urban) | 5 | 1.05 | 100% | 5% | 100% |
| Cosumnes River at Michigan Bar (foothills to the Sierra, unregulated) | 1 | 0.68 | 100% | 32% | 100% |
| Arroyo Hondo near San Jose (interior Coast Range) | 2 | 0.74 | 100% | 26% | 100% |
| Napa River near Napa (Coast Range) | 1 | 0.70 | 100% | 30% | 100% |
| Alameda Creek above the diversion dam near Sunol (interior Coast Range) | 2 | 0.85 | 100% | 15% | 100% |
| All | 19 | 0.93 | 95% | 14% | 100% |

Less its nudge: the model's own flow, as at an ungauged creek

| Catchment | Storms | Over measured, median | Within ×2 | Median error | Nearer than leaving it out |
| --- | --- | --- | --- | --- | --- |
| Dry Creek near Galt (the Mokelumne's virtual gauge, gauged again from June 2025) | 4 | 0.80 | 75% | 54% | 100% |
| Black Creek near Copperopolis (Sierra foothills, beside the Calaveras) | 4 | 0.85 | 100% | 15% | 100% |
| Arcade Creek near Del Paso Heights (valley floor, mostly urban) | 5 | 1.08 | 100% | 8% | 100% |
| Cosumnes River at Michigan Bar (foothills to the Sierra, unregulated) | 1 | 0.51 | 100% | 49% | 100% |
| Arroyo Hondo near San Jose (interior Coast Range) | 2 | 0.78 | 100% | 22% | 100% |
| Napa River near Napa (Coast Range) | 1 | 0.68 | 100% | 32% | 100% |
| Alameda Creek above the diversion dam near Sunol (interior Coast Range) | 2 | 0.98 | 100% | 14% | 100% |
| All | 19 | 0.92 | 95% | 16% | 100% |

| Catchment | Storm | Measured (hm³) | NWM storm part (hm³) | Less its nudge (hm³) |
| --- | --- | --- | --- | --- |
| Dry Creek near Galt | 25 Dec 2025 | 5.12 | 0.85 | 0.85 |
| Dry Creek near Galt | 04 Jan 2026 | 15.15 | 14.04 | 14.04 |
| Dry Creek near Galt | 16 Feb 2026 | 24.63 | 16.55 | 16.55 |
| Dry Creek near Galt | 22 Apr 2026 | 2.32 | 4.05 | 4.05 |
| Black Creek near Copperopolis | 16 Nov 2025 | 1.25 | 1.23 | 0.97 |
| Black Creek near Copperopolis | 24 Dec 2025 | 1.49 | 1.43 | 1.37 |
| Black Creek near Copperopolis | 01 Jan 2026 | 2.37 | 2.28 | 2.33 |
| Black Creek near Copperopolis | 16 Feb 2026 | 2.56 | 1.67 | 1.97 |
| Arcade Creek near Del Paso Heights | 13 Nov 2025 | 1.50 | 1.60 | 1.62 |
| Arcade Creek near Del Paso Heights | 25 Dec 2025 | 1.69 | 1.93 | 1.93 |
| Arcade Creek near Del Paso Heights | 04 Jan 2026 | 2.13 | 2.24 | 2.28 |
| Arcade Creek near Del Paso Heights | 16 Feb 2026 | 2.72 | 2.74 | 2.79 |
| Arcade Creek near Del Paso Heights | 21 Apr 2026 | 1.45 | 1.52 | 1.57 |
| Cosumnes River at Michigan Bar | 04 Jan 2026 | 42.86 | 28.96 | 21.66 |
| Arroyo Hondo near San Jose | 04 Jan 2026 | 3.44 | 2.70 | 2.79 |
| Arroyo Hondo near San Jose | 17 Feb 2026 | 8.32 | 5.82 | 6.30 |
| Napa River near Napa | 03 Jan 2026 | 23.83 | 16.70 | 16.15 |
| Alameda Creek above the diversion dam near Sunol | 04 Jan 2026 | 1.38 | 1.26 | 1.55 |
| Alameda Creek above the diversion dam near Sunol | 17 Feb 2026 | 3.09 | 2.43 | 2.59 |

## The operational 18-hour forecast, October 2024 to April 2026 (forecast.py)

Each issue is a short-range forecast issued at 00:00 or 12:00 UTC on a storm day, read at leads of 3 to 18 hours. Its storm water is each lead's flow above the least of the analysis over the 72 hours before the issue and of the forecast since, as `fdmr_runner.virtual` takes it. The measured storm water is the gauge's hourly flow over the same 18 hours, above its own least of the 72 hours before. "Held" carries the analysis's storm flow at the issue flat for the 18 hours. Issues with no measured storm water to come are dropped. The forecasts start from the analysis, so at the assimilated gauges they start nearer the truth than an ungauged creek's would. Dry Creek near Galt is not assimilated.

As published

| Catchment | Issues | Forecast over measured, median | Within ×2 | Median error | Nearer than leaving it out | Held: median error | Forecast nearer than held |
| --- | --- | --- | --- | --- | --- | --- | --- |
| Dry Creek near Galt (the Mokelumne's virtual gauge, gauged again from June 2025) | 40 | 1.03 | 42% | 67% | 75% | 84% | 62% |
| Black Creek near Copperopolis (Sierra foothills, beside the Calaveras) | 62 | 0.97 | 52% | 58% | 71% | 75% | 45% |
| Arcade Creek near Del Paso Heights (valley floor, mostly urban) | 79 | 2.72 | 32% | 172% | 35% | 100% | 43% |
| Cosumnes River at Michigan Bar (foothills to the Sierra, unregulated) | 21 | 0.22 | 5% | 80% | 81% | 57% | 33% |
| Arroyo Hondo near San Jose (interior Coast Range) | 39 | 1.02 | 67% | 34% | 74% | 59% | 64% |
| Napa River near Napa (Coast Range) | 53 | 0.81 | 66% | 38% | 85% | 54% | 62% |
| Alameda Creek above the diversion dam near Sunol (interior Coast Range) | 44 | 1.27 | 52% | 53% | 68% | 69% | 52% |
| All | 338 | 1.09 | 47% | 68% | 66% | 75% | 52% |
| The quarter of issues with the most storm water to come | 84 | 0.71 | 65% | 36% | 100% | 56% | 67% |

By volume, all issues: forecast 0.73 of the measured, error 50% of it; held 55%; left out 100%.

The analysis less its nudge, as at an ungauged creek

| Catchment | Issues | Forecast over measured, median | Within ×2 | Median error | Nearer than leaving it out | Held: median error | Forecast nearer than held |
| --- | --- | --- | --- | --- | --- | --- | --- |
| Dry Creek near Galt (the Mokelumne's virtual gauge, gauged again from June 2025) | 40 | 1.03 | 42% | 67% | 75% | 84% | 62% |
| Black Creek near Copperopolis (Sierra foothills, beside the Calaveras) | 62 | 0.94 | 48% | 64% | 71% | 78% | 47% |
| Arcade Creek near Del Paso Heights (valley floor, mostly urban) | 79 | 2.71 | 32% | 171% | 35% | 100% | 43% |
| Cosumnes River at Michigan Bar (foothills to the Sierra, unregulated) | 21 | 0.33 | 10% | 71% | 81% | 31% | 24% |
| Arroyo Hondo near San Jose (interior Coast Range) | 39 | 0.95 | 67% | 30% | 74% | 64% | 62% |
| Napa River near Napa (Coast Range) | 53 | 0.81 | 68% | 33% | 87% | 51% | 58% |
| Alameda Creek above the diversion dam near Sunol (interior Coast Range) | 44 | 1.23 | 50% | 51% | 68% | 77% | 52% |
| All | 338 | 1.09 | 47% | 67% | 66% | 78% | 51% |
| The quarter of issues with the most storm water to come | 84 | 0.71 | 67% | 35% | 100% | 49% | 63% |

By volume, all issues: forecast 0.74 of the measured, error 49% of it; held 51%; left out 100%.


## Matching the forecast to the analysis where they join (#166, 1 Dec 2026)

**The question.** At Arcade Creek and Michigan Bar the forecast seemed offset from the analysis where it takes over: 1.6 and 0.6 times, at the median issue, comparing the analysis at the issue with the forecast's first lead read then (f003). Would starting the forecast at the analysis's last hour fix them?

**The test.** `forecast.py` now also reads each issue's f001, the forecast's first hour, and joins the forecast to the analysis at the issue in five ways (`runoff.join_forecast`):
- unmatched, as the virtual gauges take it;
- shifted by the analysis less f001, whole or faded linearly to nothing at 18 hours;
- scaled by the analysis over f001, whole or faded.

The tables are scored as above (the same 338 issues), each against the unmatched forecast. "Nearer than unmatched" counts the issues whose 18-hour storm water is nearer the measured.

**As published**

| Join | All: median ratio, error | The quarter with the most water: median ratio, error | Dry Creek near Galt: median ratio, error | Arcade Creek near Del Paso Heights: median ratio, error | Cosumnes River at Michigan Bar: median ratio, error | All: volume error | Nearer than unmatched |
| --- | --- | --- | --- | --- | --- | --- | --- |
| unmatched | 1.09, 68% | 0.71, 36% | 1.03, 67% | 2.72, 172% | 0.22, 80% | 50% | 0 better, 0 worse |
| shifted | 1.10, 60% | 0.77, 29% | 1.02, 68% | 2.87, 187% | 0.68, 43% | 43% | 204 better, 106 worse |
| shifted, faded over 18 h | 1.10, 63% | 0.72, 34% | 1.02, 68% | 2.87, 187% | 0.44, 59% | 47% | 212 better, 109 worse |
| scaled | 1.04, 63% | 0.71, 39% | 1.00, 68% | 2.87, 187% | 0.50, 60% | 47% | 203 better, 118 worse |
| scaled, faded over 18 h | 1.08, 64% | 0.72, 38% | 1.01, 68% | 2.83, 183% | 0.32, 72% | 48% | 209 better, 111 worse |

The forecast's first lead (f001) over the analysis at the issue, median: Dry Creek near Galt 1.00; Black Creek near Copperopolis 0.99; Arcade Creek near Del Paso Heights 1.10; Cosumnes River at Michigan Bar 0.69; Arroyo Hondo near San Jose 1.00; Napa River near Napa 0.99; Alameda Creek above the diversion dam near Sunol 0.99.

**The analysis less its nudge, as at an ungauged creek**

| Join | All: median ratio, error | The quarter with the most water: median ratio, error | Dry Creek near Galt: median ratio, error | Arcade Creek near Del Paso Heights: median ratio, error | Cosumnes River at Michigan Bar: median ratio, error | All: volume error | Nearer than unmatched |
| --- | --- | --- | --- | --- | --- | --- | --- |
| unmatched | 1.09, 67% | 0.71, 35% | 1.03, 67% | 2.71, 171% | 0.33, 71% | 49% | 0 better, 0 worse |
| shifted | 1.10, 70% | 0.70, 38% | 1.02, 68% | 2.90, 190% | 0.39, 71% | 49% | 128 better, 167 worse |
| shifted, faded over 18 h | 1.09, 66% | 0.71, 37% | 1.02, 68% | 2.89, 189% | 0.35, 75% | 49% | 136 better, 173 worse |
| scaled | 1.08, 67% | 0.70, 39% | 1.00, 68% | 2.90, 190% | 0.36, 75% | 50% | 136 better, 173 worse |
| scaled, faded over 18 h | 1.09, 65% | 0.71, 38% | 1.01, 68% | 2.82, 182% | 0.35, 77% | 49% | 136 better, 173 worse |

The forecast's first lead (f001) over the analysis at the issue, median: Dry Creek near Galt 1.00; Black Creek near Copperopolis 1.00; Arcade Creek near Del Paso Heights 1.00; Cosumnes River at Michigan Bar 0.95; Arroyo Hondo near San Jose 0.99; Napa River near Napa 1.01; Alameda Creek above the diversion dam near Sunol 1.01.

**What it shows.**
- **There is no offset at the join where the virtual gauges are.** Without the nudge, the forecast's first hour is 0.95–1.01 of the analysis at every test creek, Arcade (1.00) and Michigan Bar (0.95) among them.
  - The 1.6 at Arcade was measured at f003, three hours in. By then the forecast has already risen with its own rain: it over-forecasts that urban creek's storm water at every join (2.7–2.9 times the measured).
  - As published, Michigan Bar's f001 is 0.69 of the analysis. That is the gauge's nudge: the analysis carries it and the forecast drops it.
- **As published, shifting looks better** (median error 68% → 60%, by volume 50% → 43%, 204 issues nearer and 106 further, Michigan Bar 0.22 → 0.68 of the measured). That is only because it carries an assimilated gauge's nudge into the forecast, and an ungauged catchment has none to carry.
- **As at an ungauged creek, every way of matching is worse than none.** Shifted: 128 issues nearer, 167 further, median error 67% → 70%. Dry Creek near Galt, which the model does not assimilate, does not move under any of them (1.03 → 1.00–1.02, error 67% → 68%).
- **So the live rule is unchanged** (`fdmr_runner.virtual` joins the forecast as it is). Arcade's and Michigan Bar's misses are the forecast's own, and no join fixes them. A virtual catchment like Arcade, small, urban and fast, will be over-forecast the same way, and there is no gauge to see it. That is a limit of the National Water Model's short-range forecast, recorded here, not a step at the join.
