# Does the existing depth atlas cover the Bay channel survey?

[Sturgeon lab notebook](https://tripofisch.com/sturgeon/lab-notebook/strait-section-atlas-20261229.html) · Bay and coastal interfaces · 2026-12-29 · completed

The mapped Carquinez channel was much deeper and narrower in the west. A proposed northern shortcut crossed a gap.

## Question

Can the previously archived regional elevation surface support measured sections if the NOAA grid request fails?

## Method

NOAA’s subset request timed out and returned a server error on retry. Retain those missing inputs. The previous campaign’s data catalog identifies survey.pmtiles by SHA-256. Verify its identity, use the existing Terrarium elevation decoder at zoom 14, compare the 10 m DWR raster where it overlaps, and treat zero-coded terrain as missing rather than a known zero elevation. Use only the projection and mask of the published survey archive. No access to old target runs or tide scores.

Apply the same geographic audit as the first section plan. Before using numerical hydraulic forecasts publish the measured section inventory with support, length, bed, width, area and contiguous water checks. Model forecast follow-ups must register separate tests on the unchanged calendar.

## Measured

Check for shallow pond crossings, disconnected sea cells or masked data using the mapped regional water polygons. Include both bank geometry and the retained depth profile where supported. Distinguish effects that arise from the atlas coverage from true terrain evidence. A shoreline mask cannot support a new connection on its own.

## Results

The main route had mapped water at all 2,933 samples. The northern alternative lacked mapped water and terrain at 32 of 912 points.

Seven cross sections in west Carquinez averaged 1,259 m wide with mean depth 14.72 m. The earlier section was 2,369 m wide and 5.69 m deep. The overlapping DWR elevations differed by about 0.12 m in the typical within-section comparison.

Across all seven routes, 49 transects recorded connected width, depth, map limits and other wet areas. One broad Gate section reached the sampling limit.

## Physics

A route can pass over mapped water yet include inactive flats in its cross sections. The overlapping terrain sources share inputs and one postdates the replay years.

## Prediction

This is geographic evidence. It does not establish better tide or current predictions.

## Decision

Test measured strait profiles with a separate travel-length intervention. Retain the effective Gate section and exclude the unsupported northern route.

## Limitations

The atlas combines surveys of different vintages and sources. DWR is also one contributor to that atlas, so the two surfaces are not independent. Masked intertidal topography above the sampled water surface cannot be recovered from image values.

Historical measurements can have been revised. First receipt is unverified. No deployment.

## Reproduction

Use the supplementary replay guide with the original station, terrain and forecast receipts. Check paired support and timing in the registered plan before reading the reported comparisons.

## Record history

- 2026-12-29 · Registered hypotheses, calendar and acceptance rules before the calculation.
- 2026-12-29 · Test measured strait profiles with a separate travel-length intervention. Retain the effective Gate section and exclude the unsupported northern route.

[Evidence and original files](https://tripofisch.com/sturgeon/lab-notebook/strait-section-atlas-20261229.html#evidence) · [Record](https://tripofisch.com/sturgeon/lab-notebook/records/strait-section-atlas-20261229.json)
