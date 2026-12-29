# How well do the Bay river channels match field surveys?

At measured discharges, the current Sturgeon channel geometry typically missed cross-sectional area by **12–13 percent** across this field network. The Bear River near Wheatland had the highest station-level log error in both later years. A different section, a changed rating, tributary flow, a mobile bed and a measurement error are all possibilities. The result does not identify one cause.

The bounded archive contains 2,066 USGS channel measurements in 2017–24. Five of the 35 registered measurement sites returned no rows. Registration includes upstream or tributary sites used as transfer checks. It does not imply that every gauge supplies the current main-channel model. See the [design](design.md) and [measurement definitions](methods.md).

## The main test

Using only surveys through 2022, reconstruct later channel dimensions at the actual measured flows. Values below are the median across site-level median absolute percentage errors. Each site has the same weight. These are errors in a hydraulic reconstruction with known discharge, not an issued forecast.

| Measured quantity | 2023, 26 sites and 227 sections | 2024, 30 sites and 287 sections |
| --- | ---: | ---: |
| Cross-sectional area | 12.90% | 12.33% |
| Width | 9.16% | 10.51% |
| Mean hydraulic depth | 8.47% | 12.95% |
| Bulk velocity | 11.72% | 12.12% |
| Reported velocity | 11.79% | 12.05% |

The two independent selection procedures used 2021–22 to choose challengers. Neither passed both later years. The 365-day weighting made 2023 area log error worse, from 0.300 to 0.347. It improved 2024 from 0.362 to 0.349. An estimate of measurement method based on earlier flows reached 0.313 and 0.352. A more radical integrated profile with a separately conveying bench could not justify an extra shelf at any site. Keep all these changes out of the live model.

Borrowing a section from another gauge is a serious risk. In a station-removal test, nearest-section substitution raised the matched area log error from 0.273 to 0.543 in 2023 and from 0.324 to 0.496 in 2024. These are deliberately missing-input experiments. They do not prove a gauge is currently borrowing incorrectly.

## Two separate data problems

1. **Time of survey.** Supplying the historical fit with later fieldwork can change its answer. In an intentionally contaminated reconstruction after both annual scores were frozen, 7 of 23 directly fitted sites changed predicted area by over 5 percent at one or more earlier flow quartiles. The largest difference was 50.84 percent. The [isolated patch tests](cutoff.md) give a candidate remedy. There is no evidence here about any specific archived public forecast.
2. **Identity of a measurement.** At 21 distinct site and time keys, disagreement among simultaneous rows changed the stored answer when the row order was reversed. Some visits contain several measurements. The Yolo Bypass accounts for 23 of the 27 comparisons in which reported speed and Q/A differed by over 5 percent. Never delete or sum such rows without establishing what the agency measured.

No identical-width exception occurred over 2,970 chronological prefix fits, including the separate unique-visit sensitivity. The real rectangular laboratory exception remains independently reproducible. Every comparison and unsupported site is retained. See the [offline replay](reproduce.md).
