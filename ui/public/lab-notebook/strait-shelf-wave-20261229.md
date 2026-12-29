# Could distant coastal wind change the tide inside San Francisco Bay?

[Sturgeon lab notebook](https://tripofisch.com/sturgeon/lab-notebook/strait-shelf-wave-20261229.html) · Bay and coastal interfaces · 2026-12-29 · completed

A proposed wind-driven wave traveling up the California shelf helped in 2023 and failed in 2024.

## Question

Can a poleward shelf signal improve a pressure-only forecast at the coast and inland?

## Method

Use the previously archived 12 GEFS cases from the first weather test only, with the same UTC issue and information checks. Model the offshore transect from south to north at 35°N 121°W, 36°N 122°W, 37°N 122.5°W and 38°N 123°W. This is a forcing transect. No segment is a new waterway. Project endpoint-mean wind stress onto each segment’s northward tangent after interpolating velocity to the hourly clock. Subtract stress at issue, using zero departure at all earlier times.

Approximate the change in shelf elevation as alongshore stress times segment length divided by 1025 kg/m³, 9.80665 m/s² and a nominal 100 m shelf depth. Lag each term by the distance from its midpoint to the north end divided by 3 m/s, using interpolation without extrapolating future weather. Apply a 12-hour response to the sum, and add the resulting common anomaly to the 24-hour pressure response. A comparison removes travel time across all segments. Another represents the entire reach by the single Point Reyes wind with no lag and uses only the net displacement vector.

## Measured

Use the pressure experiment’s physical rules, numerical thresholds, original panel and separate site-availability diagnostic. Require improvement over the smoothed pressure forecast itself on the same support in each year. Report the full daily record, all changes and influence of deleting each launch. Compare shelf effects to pressure only, local winds and the original level-only fit. A gain sensitive to sampling or to one launch cannot justify promotion.

## Results

Adding the lagged shelf response to pressure alone reduced 2023 tide error from 7.11 to 6.01 cm. In 2024 it increased error from 6.37 to 6.51 cm, including an 11.34% increase during week two.

Instantaneous shelf stress and wind at the northern endpoint alone both gave 6.75 cm in 2024.

## Physics

Four weather grid points, a nominal 100 m depth and an assumed 3 m/s wave speed do not establish how a real coastal wave propagates.

## Prediction

The apparent benefit in the earlier year failed to transfer. Neither alternate interpretation restored it.

## Decision

Reject this implementation for prediction. A new test would need independent coastal water-level and shelf geometry evidence.

## Limitations

Stress balance and a fixed travel speed are deliberately reduced approximations. They do not establish an observed shelf wave, a known propagation time at these sites or a bathymetric survey. Pressure and wind fields share errors.

Historical measurements can have been revised. First receipt is unverified. No deployment.

## Reproduction

Use the supplementary replay guide with the original station, terrain and forecast receipts. Check paired support and timing in the registered plan before reading the reported comparisons.

## Record history

- 2026-12-29 · Registered hypotheses, calendar and acceptance rules before the calculation.
- 2026-12-29 · Reject this implementation for prediction. A new test would need independent coastal water-level and shelf geometry evidence.

[Evidence and original files](https://tripofisch.com/sturgeon/lab-notebook/strait-shelf-wave-20261229.html#evidence) · [Record](https://tripofisch.com/sturgeon/lab-notebook/records/strait-shelf-wave-20261229.json)
