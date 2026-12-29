# A smoother river path follows visible water more often

A path fitted to the 2020 photographs came within 15 m of visible water on **95.85%** of the later samples, compared with **81.44%** for the original river line. This is the average of six local river percentages across 487 fixed positions in the 2022 imagery. The Bear River and San Joaquin gained most. The Stanislaus lost one position. Both photographs had already been inspected in the [mapping study](../bay_survey_aerial_20261229/README.md), so the comparison remains developmental.

The new path can bend gradually toward the inside of a visible channel. It has to keep the same endpoints. Abrupt jumps toward individual pixels can make a line unnecessarily long, even when it appears to fit a single photograph closely.

## What transferred to the later images

| River and location | Fixed positions | Original within 15 m | Selected path within 15 m |
| --- | ---: | ---: | ---: |
| Yuba at Marysville | 94 | 100.00% | 100.00% |
| Bear near Wheatland | 121 | 44.63% | 87.60% |
| San Joaquin at Newman | 98 | 58.16% | 90.82% |
| Tuolumne at Modesto | 86 | 90.70% | 98.84% |
| Stanislaus below Goodwin | 47 | 100.00% | 97.87% |
| Yolo Bypass | 41 | 95.12% | 100.00% |

At 5 m, equal-river proximity increased from 67.34% to 91.02%. The mean of the river medians fell from 5.10 m to 0.97 m. The paired six-river resampling interval for the 15 m gain ran from +1.65 to +28.58 percentage points. That is a geographic sensitivity with six small river windows. It cannot measure survey precision.

## Why the operational model stays unchanged

The selected path passes the geometry safeguards and the main and stricter water thresholds. It fails the predeclared requirement for improvement at every tolerance. At the permissive water threshold, both paths already achieve 100% within 30 m. This is a tie. The original gate remains in force.

At Wheatland the closest station projection improves matched survey-offset proximity from 0 to 59 of 61 in both summers. Yet projecting the station and using measured surface width to adjust the hydraulic shape worsens width error in 2023 and 2024. Visible water can establish a useful planform without establishing bathymetry, travel speed or a better forecast.

Retain this path method for a test on unseen river segments. Keep gauge references, numerical transport and the public map unchanged. Review the [registered procedures](design.md), [field and sensitivity checks](methods.md), [source inventory](inputs.json), [offline replay](reproduce.md) and [checksums](receipts.json).

Spatial results are derived from USDA NAIP images distributed by the California Department of Fish and Wildlife under Creative Commons Attribution. See the [2020 catalog](https://catalog.data.gov/dataset/naip-2020-4-band-60cm-california) and [2022 catalog](https://catalog.data.gov/dataset/naip-2022-4-band-60cm-california-c05ed). No photographs are published here.
