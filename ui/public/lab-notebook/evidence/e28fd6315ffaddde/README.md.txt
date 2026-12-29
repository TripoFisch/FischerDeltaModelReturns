# A new river segment tests the bend correction

The previously chosen line optimizer passed its spatial tests in **six new windows**. At Ripon it followed the meandering Stanislaus close to visible water at **141 of 160 positions**, up from 90. The other five windows already scored 100% within 15 m on the main indicator. The geographic improvement is concentrated at one place.

The [earlier procedure](../bay_river_axis_20261229/README.md) was fixed before this study. We fitted the six new paths using 2020 orthophotos and saved their hashes before requesting any new 2022 observations. No threshold or candidate was changed.

## What the 2022 photos show

| Site | 10 m samples | Original within 15 m | New within 15 m | Largest lateral move |
| --- | ---: | ---: | ---: | ---: |
| Sacramento at Keswick | 58 | 58 | 58 | 8 m |
| Sacramento above Bend Bridge | 159 | 159 | 159 | 0 m |
| Sacramento at Colusa | 160 | 160 | 160 | 8 m |
| Sacramento at Freeport | 120 | 120 | 120 | 0 m |
| American at Fair Oaks | 104 | 104 | 104 | 2 m |
| Stanislaus at Ripon | 160 | 90 | 141 | 50 m |

With equal weight per window, support increased from 92.71% to 98.02%. With equal weight per river it rose from 85.42% to 96.04%. The paired interval for the river-weighted gain spans 0 to 31.88 percentage points. Removing Ripon eliminates the gain. A position in this test is a location along the same registered arc, with possible lateral motion. A river can score well even when its gauge is placed too far upstream or downstream.

## What the field data show

The visible line improved more than the hydraulic estimates. At the six new stations, a width adjustment using the revised line reduced 2024 area log error from 0.10273 to 0.10225 at known flow. Its 95% station-resampling interval for improvement includes zero. Area was worse in 2023 and width and depth worsened in both years. There were too few surveys close to each flight date for independent width confirmation.

**Keep the new path as a research candidate.** Do not promote it to the public map or modify hydraulic inputs on this evidence. A separate test with more narrow rivers and contemporaneous sections is needed. See [the methods and limitations](methods.md), [frozen design](design.md), [offline replay](reproduce.md) and [checksums](receipts.json).

Spatial results derive from USDA NAIP orthophotos distributed by the California Department of Fish and Wildlife under Creative Commons Attribution. See the [2020 catalog](https://catalog.data.gov/dataset/naip-2020-4-band-60cm-california) and [2022 catalog](https://catalog.data.gov/dataset/naip-2022-4-band-60cm-california-c05ed). No raw imagery is published here.
