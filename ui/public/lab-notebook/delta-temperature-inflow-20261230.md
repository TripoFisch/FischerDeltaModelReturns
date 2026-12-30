# Can a week of heat exchange predict incoming water temperatures?

[Sturgeon lab notebook](https://tripofisch.com/sturgeon/lab-notebook/delta-temperature-inflow-20261230.html) · Bay-Delta water pathways · 2026-12-30 · completed

Estimating incoming temperatures from accumulated surface heat improved the first week slightly and made the second week substantially worse. Keeping a constant input was better overall.

## Question

Can the prior weather and measured water replace the constant temperatures at the modeled inflows?

## Method

Estimate sensitivity to accumulated surface heat from each prior week, then test two heat balances and an air-temperature response without later water observations.

## Measured

Input-station errors, support and changes against the six earlier constant temperature inputs on all seven development dates.

## Results

Across 38,581 matched observations, 38 of 41 scored source histories supported a heat estimate. The air response was usable in 37. Unsupported cases kept the original constant. Vernalis on September 3 had no matching observations.

The original input scored 1.030 °C averaged by source and date. Heat relative to the preceding daily pattern scored 1.140, heat relative to the weekly mean flux 1.102 and a simple air response 1.031 °C. The two heat methods won on two starts each and the air model on four.

Week one improved from 0.849 to 0.832 °C under the primary heat estimate, then week two deteriorated from 1.157 to 1.367 °C. Each of the six source means worsened. The result persisted with a minimum sample count of 75% of elapsed hours, 1.155 against 1.042 °C.

At Freeport on the September 18 start, primary error increased from 0.407 to 0.886 °C. The weekly reference scored 0.872. The negative air coefficient there failed the admissibility rule, so the constant remained.

## Physics

A regression of water temperature on accumulated local heat can mistake advected heat for local storage. Applying the inferred response for two weeks leaves no explicit mechanism to replace warmed water with a different upstream parcel.

## Prediction

None of the three methods met the safeguards. The weak first-week advantage did not persist.

## Decision

Reject the cumulative response as an inflow driver. Test short cycles and finite replacement separately.

## Limitations

Seven reused development starts with reconstructed hydrology and later retrievals. These are retrospective tests, with weather and water support through hour 334 or 332. No protected period was opened.

The fitted depth represents sensitivity, not surveyed bathymetry. One Delta weather estimate cannot capture every upstream catchment. A count of quarter-hour readings can overstate the number of hours represented.

## Reproduction

Follow the linked guide from the project root. Use the frozen archive and trusted replays for numerical reproduction. The synthetic and table checks run without private inputs.

## Record history

- 2026-12-30 · Registered before evaluation.
- 2026-12-30 · Reject the cumulative response as an inflow driver. Test short cycles and finite replacement separately.

[Evidence and original files](https://tripofisch.com/sturgeon/lab-notebook/delta-temperature-inflow-20261230.html#evidence) · [Record](https://tripofisch.com/sturgeon/lab-notebook/records/delta-temperature-inflow-20261230.json)
