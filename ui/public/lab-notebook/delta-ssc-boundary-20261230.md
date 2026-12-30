# Can incoming tidal flow tell us when more mud enters the Delta?

[Sturgeon lab notebook](https://tripofisch.com/sturgeon/lab-notebook/delta-ssc-boundary-20261230.html) · Bay-Delta water pathways · 2026-12-30 · completed

A tide-matched estimate reduced the Benicia incoming sediment error by 17.8% and the average of five station errors by 1.4% on the November 19 replay. Almost all of the inland change was at Mallard Island.

## Question

Does estimating incoming concentration by flow direction and strength improve both the boundary estimate and the interior suspended sediment?

## Method

Use only the reconstruction's inputs up to the issue and solver flows over the window. Compare a transported-mass mean, a paired tide repeat and a matched hydraulic phase reconstruction. Use the two USGS estimated concentrations after the issue only for checking the boundary.

## Measured

Score exact quarters against the two-sensor mean, the individual sensors and the five configured interior proxies. Check held readings, systematic errors and sensitivity to the two sensor depths.

## Results

Of 1,328 matched USGS depth pairs, the modeled current entered the network on 657. On these quarters the paired sensor mean was 37.88 mg/L. The 25-hour hold underestimated it by 14.56 mg/L. The upper and lower estimates differed by an average absolute 13.52 mg/L across both current directions.

Incoming paired-mean RMSE in mg/L was 17.59 for the 25-hour hold and 17.61 for the last reading. It was 16.53 for a transport-weighted hold, 17.68 for repeating a tide and 16.98 for matching tidal flow and its previous hour's change alone. Varying neighbors from 12 to 50 gave 16.99 to 17.20. Restoring the recent daily level to the matched deviations reduced RMSE to 14.46 and MAE from 14.63 to 11.49.

The daily-level alternative lowered the five-gauge average RMSE from 4.366 to 4.304 mg/L and MAE from 3.020 to 2.965. Mallard Island fell from 5.475 to 5.164 mg/L. Holland Cut worsened by 0.00006 mg/L and differences at the other three gauges were even smaller. First-week, late and exact-hour average errors all fell. Holding the interior stations remained closer overall, with mean RMSE 3.774 mg/L.

## Physics

The incoming water carried a different sediment signal from the departing water. Ending every forecast at a constant concentration missed some of this variation. The numerical budgets still closed.

## Prediction

This diagnostic improved the estimated boundary input, with one appreciable gain inland. Earlier-date transfer is a separate test.

## Decision

Retain the tide analogue for an earlier development check only. The follow-up found a regression at Mallard Island and therefore withheld integration.

## Limitations

The Benicia series are continuous USGS estimates used by the model, four kilometres from the sea boundary. This tests the input estimate separately from the interior model. The paired-depth average is an approximation, and the inland gauges are turbidity proxies. The trial reuses one historical water reconstruction with observations retrieved later.

## Reproduction

Use ocean.py for the four inland alternatives and the separate boundary evaluation. All operating inputs, methods and commands are described in the attached protocol and replay instructions.

## Record history

- 2026-12-30 · Registered separate boundary tests and rejection rules before examining any post-issue boundary concentration values.
- 2026-12-30 · Recorded four alternatives and separate depth results. A second origin tests repeatability in delta-tide-origin-20261230.

[Evidence and original files](https://tripofisch.com/sturgeon/lab-notebook/delta-ssc-boundary-20261230.html#evidence) · [Record](https://tripofisch.com/sturgeon/lab-notebook/records/delta-ssc-boundary-20261230.json)
