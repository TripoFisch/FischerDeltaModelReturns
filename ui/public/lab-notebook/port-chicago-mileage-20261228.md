# Which Port Chicago does the benchmark measure?

[Sturgeon lab notebook](https://tripofisch.com/sturgeon/lab-notebook/port-chicago-mileage-20261228.html) · Bay-Delta river hydraulics · 2026-12-28 · completed

The archive follows the upstream measured series while the legacy model output is near the old reporting point.

## Question

Does the archived series represent the original kilometre 64 compliance point or the gage moved upstream to kilometre 66?

## Method

Inspect the immutable measurement metadata and code path, matching upstream published station IDs. Compare the fixed reference output with in-reach samples at each published position, nearest branch and diagnostics at the projected point. Include the agency stations for Antioch, Collinsville and Prisoners Point. Repeat all six starts without changing the water, initialization, interpolation method or original score. No inference from a favorable score. Compare the new and old positions against measured conductivity and holding. No head-to-head claim between different output distances.

## Measured

A coordinate correction needs independent evidence connecting the observation feed to the location, channel and dates, plus a supported projection and no mixed station aliases. A different sampling position requires a rerun of both models there before it can replace a matched comparison.

## Results

On all eleven paired October dates the archived daily value was closer to measured kilometre 66 than calculated kilometre 64 under either day definition. None had complete hourly coverage at every quarter hour.

Using the projected upstream position raised mean Sturgeon RMSE from 2,458 to 3,609 µS/cm over six starts. Holding scored 4,024. All six shifted results were worse.

## Physics

Moving a sampling point can expose a large upstream gradient without changing transport.

## Prediction

This diagnostic is one-sided. A different output position requires matching QUAL there as well.

## Decision

Flag the legacy point and preserve both readings of the comparison. Do not replace the head-to-head score with a shifted Sturgeon series.

## Limitations

Sturgeon 2.1.3 d4fb95ab plus the earlier guarded Delta restart (research_start.initialize, notebook manifest 8d4000f2). Use all six previous development starts in 2026, August 19, September 3, October 3 and 18 and November 2 at 08 UTC for 336 hours, November 19 at 12 UTC for 332. Use the same issue cutoff, physical clocks and eight stations excluded from the restart. Historical boundaries can be reconstructed after issue. No new real-time skill claims. Do not open the protected reserve. No production change.

These development windows have been examined before. Sensor locations and provisional readings carry uncertainty. Historical forcing can include reconstructed values. No change was deployed.

## Reproduction

Use reproduce.md and receipts.json for run order and input hashes. See matched.md for station support. Full hydraulic and transport reruns need the original private packages.

## Record history

- 2026-12-28 · Registered before evaluating the new candidate.
- 2026-12-29 · Closed the record after the research guest checks. Flag the legacy point and preserve both readings of the comparison. Do not replace the head-to-head score with a shifted Sturgeon series.

[Evidence and original files](https://tripofisch.com/sturgeon/lab-notebook/port-chicago-mileage-20261228.html#evidence) · [Record](https://tripofisch.com/sturgeon/lab-notebook/records/port-chicago-mileage-20261228.json)
