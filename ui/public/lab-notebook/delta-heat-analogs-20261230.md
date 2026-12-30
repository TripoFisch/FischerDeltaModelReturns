# Can a forecast recognize a day when it may miss a cooling event?

[Sturgeon lab notebook](https://tripofisch.com/sturgeon/lab-notebook/delta-heat-analogs-20261230.html) · Bay-Delta water pathways · 2026-12-30 · completed

Earlier days with similar modeled warming or cooling cut days 2–7 water temperature error by 17.5%. Week two worsened and the estimated ranges missed too often.

## Question

Are past errors on similar simulated warming or cooling days more useful than a single margin for the entire week?

## Method

Find earlier days with similar modeled water changes, using the two independent calculations of heating and water initialization. Compare directional and uncertainty estimates with a full set of earlier days.

## Measured

Evaluate the same four starts and 26,382 readings, including station, lead, last-day, worst-start and second-week safeguards.

## Results

The transition match changed root mean square error from 0.518 to 0.427 °C for days 2–7 and from 0.687 to 0.743 °C in week two. Overall error moved from 0.616 to 0.605 °C.

The five-feature match depended on a median of 1.83 effective earlier starts before shrinkage. Its overall root mean square error was 0.676 °C. The two daily changes alone gave 2.96 effective starts.

The original range covered 76.4% of quarters. The daily changes covered 69.5%, trends alone 62.9% and all five features 62.3%.

## Physics

Daily changes describe how the two water simulations respond to thermal conditions. Similar temperatures can result from different heat sources or replacement by other water.

## Prediction

The most specific match produced the worst overall point prediction. The daily changes helped at intermediate leads but transferred the wrong correction into the second week.

## Decision

Reject a correction throughout the forecast. Check whether the effect expires after the first week.

## Limitations

Four related development starts from October and November 2026 use reconstructed hydraulics. All earlier training readings have late or unconfirmed retrieval times. These historical calculations cannot establish operational reliability.

The effective count summarizes concentration of weights. Individual days in one issue remain correlated.

## Reproduction

Use the comparison guide from the project root. The checks work with the committed reports. Reproduction from measurements requires the verified private archives.

## Record history

- 2026-12-30 · Registered before evaluation.
- 2026-12-30 · Reject a correction throughout the forecast. Check whether the effect expires after the first week.

[Evidence and original files](https://tripofisch.com/sturgeon/lab-notebook/delta-heat-analogs-20261230.html#evidence) · [Record](https://tripofisch.com/sturgeon/lab-notebook/records/delta-heat-analogs-20261230.json)
