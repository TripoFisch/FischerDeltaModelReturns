# Did the Bay tide rise or fall by the amount we forecast?

[Sturgeon lab notebook](https://tripofisch.com/sturgeon/lab-notebook/bay-issued-tides-20261231.html) · Forecast verification · 2026-12-31 · running

The map gives hourly Bay levels. We have had no permanent record of what it said about the tides at our seven gauges.

## Question

How closely do issued changes in tide level match the next hour of measurements across San Francisco Bay?

## Method

Keep the issued forecast tied to its publication receipt. Read the nearest supported Bay grid node and compare changes over identical hours at each gauge.

Use intervals beginning after capture. Separate shorter records from full 14-day forecasts.

## Measured

Hour-to-hour water-level change in cm and the fraction within 5, 10 and 20 cm.

## Results

Six gauges were 65 to 302 metres from a Bay node. At Point Reyes the closest remaining node was 2,929 metres away after the coast cut. We excluded it under the 2 km rule.

We froze 335 future hourly levels per supported location at 03:47:19 UTC. Reading the same receipt again left the original predictions intact. The earliest complete hour ends at 05:00 UTC. There are no measured outcomes yet.

## Physics

The difference removes the fixed vertical offset between model and gauge.

## Prediction

Waiting for measurements taken after capture.

## Decision

Do not use reconstructed forecasts to fill the missing record.

## Limitations

Rise and fall cannot tell us the absolute height of the water. Some sites help drive the model and the first part of the Bay forecast depends on NOAA.

## Reproduction

Run capture.py with the data root and region directory at publication. Retain the private signal archive, original ledger and gauge store. Run the linked scoring program with the same UTC cutoff and compare the result with the first receipt. The public receipt omits raw series.

Run pytest on test_capture.py and the adjacent forecast evidence tests with the project Python environment. These tests use constructed series.

## Record history

- 2026-12-31 · Registered the prospective check before extraction.
- 2026-12-31 · First verified capture and duplicate protection passed. The scorer passed all eight tests including false receipts, missing endpoints, the cutoff, offsets and first-issue selection.

[Evidence and original files](https://tripofisch.com/sturgeon/lab-notebook/bay-issued-tides-20261231.html#evidence) · [Record](https://tripofisch.com/sturgeon/lab-notebook/records/bay-issued-tides-20261231.json)
