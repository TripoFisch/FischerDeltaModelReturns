# Is the result weaker when Oroville storage is low?

[Sturgeon lab notebook](https://tripofisch.com/sturgeon/lab-notebook/riffle-control-storage-20261229.html) · Feather intake operating uncertainty · 2026-12-29 · completed

Low measured storage coincided exactly with a single autumn.

## Question

Does measured starting volume separate the storage conditions under which thermal changes transfer?

## Method

Split at one million acre-feet using the previous daily mean of ORO15 only. This historical planning level is an independent reference and does not identify the cold pool. Below it, test a separate conservative scenario in which cooling cannot take water below the coldest complete day in the previous ten days. Keep the original response if history is missing.

## Measured

Report starts per group, departures and source error per group, and how often the support restriction changes forecasts. No claim that a particular intake is available, or that storage measures thermocline depth.

## Results

All 96 starts in autumn 2021 had a preceding measured daily mean below one million acre-feet. None of the other seven season and year combinations did. One 2023 start had unknown volume.

Constraining cooling by recent measured minima altered 46 of the 266 changed hatchery forecast opportunities in 2021, with daily error of 0.603 versus 0.602°C without that constraint.

## Physics

A one-year group cannot separate an effect of low water level from any other year-specific factor.

## Prediction

The extra limit gave no consistent improvement.

## Decision

Do not infer available cold-water volume from total storage alone.

## Limitations

Register before seeing the earlier ORF data. Historical stress tests use only the existing locally preserved records and the 20 earlier queries from the previous transfer. No new source queries, withheld 2025 measurements, model edits or issued water-temperature competitor. August through early November 2021 and 2022 at the hatchery test an unseen temperature series. Some lower-river data, the 2023, 2024 and 2026 summers and spring had already been examined. Use the 2006 planning objectives as hypotheses. Actual valve operations, reservoir temperature profiles and obligations for these specific days are not known.

The temperature objectives and historical storage reference are hypotheses. We cannot identify actual operations, cold-pool depth or fish outcomes from the water-temperature gauges.

## Reproduction

Run python -B verify_final.py public and follow reproduce.md to apply the same 27 scenarios to the preserved records.

## Record history

- 2026-12-29 · Registered the comparison before evaluation.
- 2026-12-29 · Completed the registered checks and saved the comparisons and research decision. No operational change.

[Evidence and original files](https://tripofisch.com/sturgeon/lab-notebook/riffle-control-storage-20261229.html#evidence) · [Record](https://tripofisch.com/sturgeon/lab-notebook/records/riffle-control-storage-20261229.json)
