# Can upstream forecasts and spill channels be matched to both gauges?

[Sturgeon lab notebook](https://tripofisch.com/sturgeon/lab-notebook/river-spill-archive-20261229.html) · River ensemble and spill · 2026-12-29 · completed

All twenty issue dates supplied the seven required NOAA flow series in both products.

## Question

Do the CNRFC Bend, Butte City, Colusa, Wilkins and weir products have the right timestamps, locations and units for routing?

## Method

Read the earlier archived hourly CNRFC products and CDEC sensor 20, verify the agency point crosswalk, projection and ordering with archived California metadata on the Sturgeon centerline. Preserve flags, units, duplicate checks, issue source times, validity and all missing coverage. Repeat the two-hour measurement and 20-hour publication guards.

## Measured

Exclude mismatched or unavailable guidance and never replace missing weir observations with dry flow. Require identical forecast forcing after removing future readings, shared observed target hours and verification that mapped weirs are on the intended reach.

## Results

The three periods had 43, 44 and 42 ensemble traces. Each startup used a history ending at least two hours before nominal issue. Removing later readings left the forecast inputs unchanged.

The centerline projected the correct weir order. Moulton and Colusa Weir markers were 608 and 484 m from the main axis. Their spill points are approximate.

## Physics

A bank weir can be far from the modeled river center. The Butte City origin also comes from rounded agency coordinates.

## Prediction

Sixty-five archived inputs including five station pages supported the three periods.

## Decision

Carry the point crosswalk and chronology checks into later flow studies without changing the official coordinates.

## Limitations

Offline Sacramento River comparisons at Colusa and below Wilkins Slough. Retain 2024 winter and fall as development. Lock the numerical alternatives, forecasts, score definitions and candidate before opening the CDEC-only January and February 2023 reverse check. These are previously studied forecast calendars. No continuous USGS data or protected 2025 observations. Only archived guidance with a documented nominal cycle, valid timestamps and an early source modification proxy is eligible. Original operational delivery and rating revisions are uncertain. No production change.

The numerical tests are isolated research only. No production change. Forecasts share NOAA guidance. A single storm may be counted by several launches.

## Reproduction

Use an isolated workspace and restore the earlier tributary-rain and tributary-route input archives. Follow the offline instructions, then run python -B verify_spill.py all with the separate acquisition cache. Without that cache the source links, results and original public-file checksums remain available.

## Record history

- 2026-12-29 · Registered the comparison before evaluation.
- 2026-12-29 · Completed the registered checks and saved the comparisons and research decision. No operational change.

[Evidence and original files](https://tripofisch.com/sturgeon/lab-notebook/river-spill-archive-20261229.html#evidence) · [Record](https://tripofisch.com/sturgeon/lab-notebook/records/river-spill-archive-20261229.json)
