# Where wide corridors count too much water

The [tidal study](tidal.md) found a physically important conflict. More water fits through the broad footprint, but the stored volume can be much too large. Compare the local 10 m terrain with [DWR's April 2018 Franks Tract acoustic survey](../../../regions/sf-bay-delta/bathymetry/franks_tract.json) in 50 m bins. Each bin counts once. The products can share source observations, and their vintages and support differ.

No bin center falls within 40 m of the preferred route. Within 100 m there are 21 centers covering 2,997 soundings. Terrain is 0.576 m higher on average and the mean absolute difference is 0.636 m. Within 200 m there are 119 centers covering 18,188 soundings. Mean signed and absolute differences are 0.077 and 0.254 m. These measurements support inspecting the bed around the margin but cannot determine a channel boundary or a flow.

Flag a possible reservoir cell within 25 m of a bin. At 1.5 m NAVD88 those cells hold 8.04% of the 100 m footprint and 26.72% of the 200 m footprint while accounting for only 1.2% and 1.3% of friction work. Assign half the work of a face to each incident cell. Retain all pressure cases, clipping to the perpendicular end planes plus a 7.07 m grid tolerance, then removing flagged cells, then protecting the nominal half-width from that removal. Keep only connected terrain.

| Case | Mean water vs branch | Gross storage change vs branch |
|---|---:|---:|
| 40 m full | 98.7% | 97.7–98.5% |
| 100 m full | 138–139% | 160–161% |
| 100 m clipped | 131–132% | 154–155% |
| 100 m clipped and excluded | 118–119% | 133–134% |
| 100 m protecting center | 119% | 134–135% |
| 200 m full | 251–253% | 305–307% |
| 200 m clipped and excluded | 127–128% | 149–150% |

None of twelve cases passes all dates for face agreement and both storage measures within 20%. As a diagnostic only, inserting the original storage change into the 100 and 200 m full cases clears both flow gates on every date. This implicates how the margin is counted. See [all controls](survey.json), [exclusive storage](joint.md) and the [replication instructions](README.md).
