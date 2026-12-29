# Where is the tidal water stored?

## Historical reference

The [San Francisco district's 1975 engineering chapter, Plate II-14](https://www.spn.usace.army.mil/Portals/68/docs/Dredging/LMTS/1975/1975-11.pdf#page=15) credits the district's 1963 Comprehensive Survey of San Francisco Bay and Tributaries, Appendix H, hydraulic model studies, volume I. The indexed chapter identifies the two reaches, names along them, distance from the Golden Gate in feet and tidal volume in billions of cubic feet. It describes a maximum near the Golden Gate followed by dwindling exchange inland. The image itself was unavailable to the study downloader, as the [receipt](district-source.json) records. We could verify the caption and attribution through indexed text, but could not read individual chart values or examine the original 1963 procedure. We have no paired physical-model errors.

Sections 2.054 to 2.056 distinguish a mean-tide inventory of 235 billion cubic feet from a possible change of 50 billion cubic feet between the higher high and lower low reference stages. An inventory, a difference of tidal datums and a sequence of one-way volumes are three different quantities. Do not add four exchanges and compare that gross movement to the inventory. The chapter's Table II-4 is credited to 1966. Neither it nor the inventory is a direct reading of the plotted 1963 experiment.

## Controlled spatial comparison

See [frozen section choices](district-sections.md), [code](district.py) and [all four profiles](district.json). Each cut isolates the connected water landward of an approximate historical location. The figure shows the actual section faces. Distances on the right are categorical. The historical end stations at Guadalupe Slough and Chipps Island have no modeled transect in this comparison.

![Twelve cuts and their tidal volumes](district.png)

For each of the 56 astronomical components fit through December 28, 2022, compute Q positive inward through the selected cut, E positive outward through the eastern boundary, and S the complex sum of landward wet area times elevation. Every interior face cancels exactly except the cut. The equation iω S = Q − E holds with normalized error below 9 × 10⁻¹⁵ over all cuts and variants. To obtain the mixed tide, reconstruct 15-minute samples over the same 362 days, linearly locate flow reversals, integrate the linear flux pieces between them and difference storage interpolated to those times. Drop incomplete endpoints. The average absolute gap in each cut's numerical balance is below 0.037% of the mean exchange. Repeating at 7.5 minutes changes the mean one-way volume by less than 0.10%.

| Approximation | Mean absolute mixed exchange in billion ft³ | Separate face groups |
| --- | ---: | ---: |
| Dumbarton | 2.64 | 2 |
| San Mateo | 8.09 | 1 |
| Hunters Point | 25.18 | 1 |
| Oakland | 29.41 | 2 |
| Entrance | 58.29 | 1 |
| Richmond | 22.15 | 1 |
| San Pablo | 21.12 | 2 |
| Pinole | 11.65 | 4 |
| Davis Point | 8.23 | 1 |
| Carquinez | 8.12 | 1 |
| Suisun | 7.66 | 1 |
| Port Chicago | 6.16 | 1 |

Face groups use a proximity test of 1.6 mesh widths. A group does not establish a distinct channel. The Pinole proxy crosses water between roughly 38.009 and 38.192° N and includes several paths. Even a one-group cut can be quite broad. Calculate each section independently since their flow reversals occur at different times.

At the primary entrance the 699 full floods averaged 1.651 billion m³ each and the 699 full ebbs averaged 1.650 billion m³ each. During those flood intervals the landward inventory grew by 1.747 billion m³ on average because the eastern opening also brought water back. Near Port Chicago, 174.6 million m³ flowed across the cut on an average flood while only 33.9 million m³ accumulated. Another 140.7 million m³ passed out the eastern boundary. Storage alone would drastically understate throughflow there.

At 300 m the mixed entrance exchange was 58.37 billion ft³. At twice the assumed linear friction it was 51.75 billion ft³. These are alternative hydraulic calculations, not released-water volumes or particle residence times. The model omits intertidal migration. It may move too much water, consistent with large inland stage errors.

A separate, strictly M2 calculation gives 1.577 billion m³, or 1.278 million acre-ft, in one direction through the entrance. Two floods and two ebbs total 5.114 million acre-ft over 24.84 hours. [USGS Physics to Fish](https://pubs.usgs.gov/publication/ofr20231087/full) gives an approximate four-million-acre-foot exchange under its single-constituent convention. The difference is a reason to check geometry, amplitude and dissipation. It is not a measured error bar. No amplitude factor or other parameter was fitted to these historical estimates.
