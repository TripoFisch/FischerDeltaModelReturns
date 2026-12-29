# How geometry affects Sturgeon's tide and current calculation

**The survey mesh carried the tide inland more accurately than the earlier fixed-drag Bay grid.** The five-gauge error in 2024 fell from 17.07 to 15.63 cm. Estimates built independently at each gauge were still much closer, at 7.23 cm. The hypothesis that a wave moving north along the coast could explain the remaining error failed.

The [station tables](stations.md) pair every candidate with the same readings. The [replay guide](reproduce.md) and [source index](sources.json) identify the data. All work is local research on Sturgeon 2.1.3. No released model, forecast or public score changed.

## What came from NOAA

The [NOAA archive](mesh-requests.json) for the 09 UTC cycle on 5 January 2021 contains station forecasts. It lacks a spatial forecast file for that cycle. Its same-cycle nominal nowcast file provides a static triangular mesh. We requested coordinates, depths, nodal area and triangle connectivity, with the metadata needed to read them. We did not use that file's modeled water levels, currents or field forecasts.

The [archived geometry](mesh-audit.json) has 54,120 vertices and 102,264 triangles. The summed triangle area differed from the agency's control-area sum by 0.088%. After applying the existing regional cut and island mask, the fine grid had 53,632 nodes and 101,404 triangles. Sturgeon's existing repair of narrow passages yielded 8,429 nodes and 13,163 triangles with positive sea and Delta openings.

![Water coverage and detailed comparisons against the retained January 2021 grid](footprint.png)

### Why a correct total area can mislead

Without passage repair, the nearest usable triangle missed the Redwood City gauge by 793 m. That failed the 500 m placement rule. Both uncorrected pressure trials stopped there. With repair, the offset fell to 4.4 m and all ten stations passed the stricter triangle test. The joint strict subset shared with the earlier survey still excludes Alameda. All five gauges remain in the principal score.

The repaired total was 2,578.25 km² against a retained 2,577.55 km². Exact overlay, however, showed **7.05 km² missing and 7.76 km² added**. In a separate map check, some triangle centres sit on mapped dry ground. Map and survey dates, resolution and the treatment of islands differ. Neither an integral area nor a single map can settle the edge of every wet channel.

The [pocket diagnosis](pockets.json) tested five alternatives against the same fine survey.

- Near 38.0755° N, 121.8398° W, four omitted triangles covering 6.81 ha had no shared-edge path to the main basin. A shared vertex cannot transmit a finite face discharge. We should trace this disconnection through the regional cut before treating it as open water.
- The existing geometry had two disagreements between independent triangle-location methods at fine-centroid IDs 42097 and 84542. Repeating the repair did not resolve them. An extra local ring also introduced a new overlap at an excluded island centre.
- Halving the spacing reduced missing and added areas to 1.38 and 2.36 km². Both location methods then agreed. The new grid covered a different excluded island centre, ID 100658. It failed the predeclared no-new-overlap test. None of the alternatives passed every check.

## How the tide calculation worked

[The pressure solver](native_wave.py) uses Sturgeon's triangle gradients and positive wet prisms. Surface elevation belongs to nodes. Each active triangle carries a horizontal velocity. Where only two vertices are wet, the resolved velocity lies along their common edge. Storage and pressure work use the same connections. With zero frequency and potential-flow settings, the peak relative difference from the existing unit-outflow operator was 3.51 × 10⁻⁸. The incident and reflected [test waves](analytic.json) got closer to their analytic solutions when the grid spacing was halved.

For each of the 56 tidal frequencies the model solves the horizontal momentum and volume equations together. It uses an open eastern boundary, resistance derived from Manning roughness and a rotating frame at 38° N. The sea amplitude is normalized by the San Francisco response. A prior San Francisco fit supplies the forcing. The last 72 hours supply a separate launch-specific stage adjustment at each comparison gauge. This adjustment cannot change the water moving through a triangle.

![Water level, delay and effect of rotation for the main lunar constituent](turn.png)

The [2022 prior](trial-2022-native.json) produced main lunar peaks about 53 minutes after San Francisco at Redwood City, 87 minutes at Martinez and 102 minutes at Port Chicago. The estimated prism at the offshore arc was 2.72 billion m³. It includes offshore water and cannot be compared directly with the prism at the Golden Gate. At least one wet vertex in 0.016% of active triangle area had lunar amplitude above its assigned depth. Actual inundation involves all components and weather. Fixed wet support remains a physical limitation.

With Earth's rotation disabled, 2024 average error rose from 15.63 to 16.43 cm. Reversing rotation produced 17.16 cm. Closing the eastern boundary yielded 29.20 cm. A stronger uniform drag sensitivity reached 12.80 cm, but failed the full spatial and lead-time rules. The [joint-friction experiment](../bay_shoal_20261229/README.md) improved the earlier geometry to 14.15 cm. A better mesh and a better drag law should be tested together rather than adding the two apparent gains.

### The rolling ocean wave did not survive

The [moving-boundary trial](trial-2022-north.json) imposed a 31.62 minute phase spread across the offshore arc and an amplitude ratio of 1.182 from one extreme to the other. The 56.67 m representative depth implied a **wave speed** of 23.57 m/s. This is different from the simulated water velocity. The full treatment, phase alone and the reversed gradient each rounded to 15.63 cm in 2024, the same as uniform forcing. Normalization near San Francisco removes a common complex gain. Inside the Bay little distinguishes these coastal fields in this test. This says nothing about the usefulness of a measured storm at sea.

### Water levels, current direction and scope

Across historical 14-day replays the physical calculation improved the five-gauge mean against both earlier fixed-drag survey scales in all three calendars. The 2024 gains were uneven. Port Chicago improved from 28.96 to 24.83 cm while Richmond worsened from 8.83 to 8.97 cm. Direct local tide fits won in each calendar. The archived NOAA harmonic predictions also scored lower on these panels. These were historical comparisons on known periods with different uses of recent stage measurements, without live forecast timestamps.

Six of ten supported meter and year records passed against the earlier physical control. Those were the Martinez records and both Oakland Inner Harbor bins in both years. In 2024 Southampton and Oakland Outer Harbor had better vector error and more wrong directions. Four records in 2023 lacked historical support. No supported record met the full standard against the local mixed predictor.

Preserve the archive decoder, geometry failures and conservative pressure method as research. Reject the coastal gradient as a forecast change. Resolve the island and narrow-path problems before selecting a replacement water domain. Do not infer local water speeds or marsh inundation accuracy from a pressure score.
