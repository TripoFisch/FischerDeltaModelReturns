# Can the same western water levels distinguish Sturgeon and DSM2?

[Sturgeon lab notebook](https://tripofisch.com/sturgeon/lab-notebook/montezuma-western-stage-20261229.html) · Suisun Marsh · 2026-12-29 · completed

Adding coarse Bradmoor tidal storage reduced water-level variation error against historical DSM2 HYDRO on 12 of 12 newly checked station periods. The reduction averaged just over six millimetres.

## Question

When both historical solutions use the same dates and observations, does either better reproduce water-level variations in the two additional sloughs?

## Method

Save the matched stage traces in advance of observation retrieval. Use both station positions and measure timing relative to Collinsville independently of differences in mean elevation.

## Measured

Raw and de-meaned stage RMSE and timing over the same UTC intervals. Compare both levels and the direction of improvement by site and date.

## Results

All dates at both stations cleared 400 matched quarter hours. Across the 12 station periods, mean water-level RMSE after removing each mean level was 0.56501 ft in DSM2, 0.56507 in Sturgeon, 0.56705 with added bend resistance and 0.54462 with storage.

DSM2 led the original model on all 12 pairs by very small margins. Bends improved on DSM2 once. Storage led 12 times at the water-board coordinates and all 12 at the CDEC positions, where means were 0.54454 ft with storage against 0.56485 ft in DSM2.

With the mean level retained, storage led on 11 pairs. Cygnus in August was the exception at 0.2678 vs 0.2677 ft. On November 2 all solutions missed Cygnus by about 2.56 ft. That unusually large shared departure merits a separate instrument check.

Relative tide timing error averaged 11.75 minutes for storage vs 11.89 minutes for DSM2. Storage delayed arrival, improving all six early Sunrise tides and worsening all six late Cygnus tides.

## Physics

Storage affected the tidal range at distant sites even on dates when it made timing worse. The result supports testing the actual mapped restoration and places a limit on timing claims.

## Prediction

The water-level variation result passed the supplementary historical comparison. Salt and timing still have material misses. This comparison shares historical boundary forcing and has no matched QUAL at these stations.

## Decision

Test the independently mapped openings and distinguish a reliable hydraulic improvement from a coincident measurement fault before considering a regional change.

## Limitations

This is a matched historical hydraulic reconstruction. There is no matched competitor salinity at either site in the eight-site QUAL archive.

## Reproduction

Follow western-guide.md, including the Collinsville reproduction, stage datum check and both locations. Use the stage section of western-summary.json for all supported pairs.

## Record history

- 2026-12-29 · Registered before inspecting the new numerical results.
- 2026-12-29 · All 18 replay hashes preserved on the study workstation before the two additional instruments were queried. Locked receipt SHA256 16f81b01cd85589f73332fa11f160bb3dd9bc6f8714543e3062262bea0dd953c.
- 2026-12-29 · Compared historical HYDRO with each locked Sturgeon alternative and retained all twelve matched pairs. The coarse storage advantage survived alternate location tests.

[Evidence and original files](https://tripofisch.com/sturgeon/lab-notebook/montezuma-western-stage-20261229.html#evidence) · [Record](https://tripofisch.com/sturgeon/lab-notebook/records/montezuma-western-stage-20261229.json)
