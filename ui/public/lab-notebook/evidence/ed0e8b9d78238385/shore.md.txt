# Does the signal follow the shore?

## Check the physical meaning of a pressure cell

The [2014 NASA Aqua image](https://science.nasa.gov/earth/earth-observatory/the-golden-brown-state-84032/) shows a curved coast between San Francisco and Monterey, with cloud cover over parts of the Pacific. It is useful for checking gross direction. The calculations use the [Natural Earth land polygons](https://www.naturalearthdata.com/downloads/10m-physical-vectors/) at 1:10 million scale, with distances in UTM zone 10N.

![Map of the California observations, forecast pressure samples and two more seaward paths](shelf.png)

Three of the original nine air samples have centers on mapped land. Their straight connecting segments cross a combined 138 km of land. In particular, the original 38° N, 123° W point is about 690 m inland on this small-scale map. It is a valid atmospheric sample near Point Reyes. Its pressure can inform a mixed coastal cell. A water parcel cannot be assumed to take this path.

| Barometer | Forecast point | Gauge to center | Land in nominal footprint |
| --- | --- | ---: | ---: |
| Port San Luis | 35° N 121° W | 29.2 km | 3.2% |
| Monterey | 36.5° N 122° W | 15.5 km | 28.3% |
| San Francisco | 38° N 123° W | 51.6 km | 20.9% |
| Arena Cove | 39° N 124° W | 26.8 km | 0.7% |

The connected route moves three samples half a degree west. Every segment clears mapped land by at least 4.3 km. The outer route moves every connected point another half degree west and clears land by at least 47 km. The anchor at 38° N then lies at 124° W. Coarse geometric clearance is evidence for an atmospheric sampling sensitivity only. Neither route is a measured trajectory.

[Positions and land fractions](footprint.json) · [Geographic rule](shelf-footprint-plan.md) · [Offshore alternatives](shelf-offshore-plan.md)

## Does an earlier signal to the south arrive here?

The projected straight distance from Monterey to Point Reyes is 181 km, with 35 km over land. From Port San Luis to Monterey it is 190 km, with 171 km over land. These straight segments were deliberately used as lower bounds in the [remote gauge test](shelf-incoming-plan.md). A physical route around the headlands would be longer.

| Method | First 48 hours, cm | Five-hour cutoff, cm | 14 days, cm |
| --- | ---: | ---: | ---: |
| Weighted tide only | 5.941 | 5.973 | 6.341 |
| Southern anomaly | 5.888 | 5.924 | 6.334 |
| Half-speed arrival | 6.032 | 6.059 | 6.354 |
| Local anomaly at Point Reyes | 5.972 | 5.967 | 6.346 |
| Southern level without removing pressure | 5.874 | 5.919 | 6.333 |

The primary southern gauge test improved the first 48 hours by 0.88%, short of the registered 1%. Removing no pressure passed that single threshold, but its largest station loss against the local correction exceeded 6%. Deleting one launch could also reverse the benefit against that local alternative. The half-speed approach made the average error worse. Every tested correction ends by hour 48. A check requires identical later values to the weighted parent, including gaps.

## Does propagating the pressure anomaly help?

All results below are equal-station averages of absolute water-level RMSE, in centimetres.

| Atmospheric response | 48 h | Week 2 | Day 14 | Full 14 days |
| --- | ---: | ---: | ---: | ---: |
| Weighted response | 5.941 | 6.271 | 6.863 | 6.341 |
| Poleward, 3 m/s | 5.787 | 6.260 | 6.861 | 6.306 |
| Reversed direction | 6.026 | 6.275 | 6.864 | 6.361 |
| Poleward, 1.5 m/s | 5.866 | 6.264 | 6.862 | 6.321 |
| Six-hour local response | 5.602 | 6.268 | 6.900 | 6.296 |
| Connected point alone | 5.882 | 6.221 | 6.858 | 6.300 |
| Connected path, poleward | 5.731 | 6.211 | 6.853 | 6.267 |
| Outer point alone | 5.842 | 6.161 | 6.854 | 6.263 |
| Outer path, poleward | 5.707 | 6.151 | 6.850 | 6.233 |

The poleward version at the original points beat reverse propagation but reduced the two-week error by just 0.55%, with less than 0.2% improvement in week two. The faster local response improved the first 48 hours even more. The 2021 outer point and outer path both cleared the predeclared checks. Shifting the pressure west by itself reduced the error by 1.23%. Shifting and propagating reduced it by 1.71%. Most of that gain therefore survives without the proposed wave.

[Earlier donors and transported departures](fronts.json) · [Propagation plan](shelf-pressure-wave-plan.md) · [All shoreline alternatives](offshore.json)

## Does the outer path work in other years?

We took the offshore choices back to the existing 2023 and 2024 calendars after seeing their 2021 result. These later records had informed the original pressure weighting. They supply a cross-year check of the geographic change, with no claim of a blind forecast. We verified the existing 1,500 forecast pressure and index receipts, re-extracted the additional locations and reproduced the earlier per-station scores to within 10⁻¹⁰ m.

Use the same six stations from the previous weather study. The San Francisco outage makes it a poor common target, although its barometer still supplied earlier pressure. All 12 candidate starts in 2023 and ten of 13 in 2024 had usable earlier levels at all six. Some station targets had too many gaps to score on individual starts. The joint eligibility panel differs from accepting each station view independently. The latter gives 7.23 → 6.57 cm in 2024, the earlier published research result.

| Method | 2023 first 48 h | 2023 full | 2024 first 48 h | 2024 full |
| --- | ---: | ---: | ---: | ---: |
| Earlier astronomical tide | 5.670 | 8.023 | 6.751 | 7.244 |
| Weighted response | 4.780 | 7.396 | 4.847 | 6.663 |
| Connected point | 4.783 | 7.394 | 4.808 | 6.649 |
| Connected path | 4.740 | 7.373 | 4.702 | 6.631 |
| Outer point | 4.814 | 7.407 | 4.802 | 6.645 |
| Outer path | 4.795 | 7.388 | 4.733 | 6.630 |
| Half speed | 4.809 | 7.397 | 4.767 | 6.637 |
| Southbound | 4.830 | 7.413 | 4.851 | 6.654 |
| Original point, six-hour response | 4.824 | 7.376 | 4.591 | 6.605 |
| Outer point, six-hour response | 4.801 | 7.371 | 4.438 | 6.571 |
| Full pressure strength | 4.743 | 6.778 | 4.796 | 6.541 |

The outer point lost in 2023. Poleward transport helped relative to that point in both years, but reduced 14-day error by only 0.10% in 2023 and 0.49% in 2024 versus the weighted control. A faster local response offshore improved the first 48 hours by 8.44% in 2024 and made them worse in 2023. **Keep the original weighted response for research.** Neither the offshore displacement nor propagation qualifies for replacement.

[Return plan](shelf-return-plan.md) · [2023 station results](return-2023.json) · [2024 station results](return-2024.json) · [Original weather evidence](../bay_strait_20261229/weather.md)
