# Can temporary storage reproduce earlier Cache Creek floods?

[Sturgeon lab notebook](https://tripofisch.com/sturgeon/lab-notebook/cache-passage-20261231.html) · Forecast verification · 2026-12-31 · completed

Temporary storage cut the flow error by 18% in four earlier floods. It also missed the timing of the rise by more hours. No eligible storm appeared in the second half of the earlier record.

## Question

Can a faster rise and temporary storage improve the entire downstream hydrograph?

## Method

Identify independent rises using only upstream flow. Score all complete events in both halves of the earlier archive.

Compare fixed translation with one reservoir and a cascade, checking water balance and absolute volume error.

## Measured

Hydrograph RMSE and MAE, number of wins, volume and timing errors and numerical water balance.

## Results

Four complete events qualified. Five other starts were too close to an earlier one. Holding the pre-event flow scored 37.70 m³/s. Fixed translation gave 14.32, one store 11.68 and the cascade 11.67. Both storage trials won three of four events.

The cascade cut mean absolute flow error from 8.25 to 7.60 m³/s and mean absolute volume error from 1.99 to 1.79 million m³. The storage balance closed within 0.000001 m³ before the nonnegative limit. The limit added 97 m³ across the four cascade runs.

Mean absolute half-rise timing error went from 1.75 hours at fixed delay to 8.75 and 8.50 hours in the two storage trials. All four floods fell between December 2025 and March 2026. The second half had none, failing the temporal coverage requirement. Three constructed checks passed.

## Physics

Temporary storage can spread a pulse and separate rising time from peak time.

## Prediction

Transfer has to be verified against older events before a new live test.

## Decision

Keep the existing forecast. Look for independent floods in other years and evaluate rise timing separately from overall flow error.

## Limitations

The measured upstream input is known throughout. This is a routing test, not a forecast. Diversions and intermediate inputs are unresolved.

## Reproduction

Run routing.py STATION_DATABASE NEW_RESULT on the frozen observations. The dated protocol specifies both the earlier window and withheld week. Run the three companion tests.

## Record history

- 2026-12-31 · Registered before choosing earlier events. Only the time range and count of available gauge values had been inspected.
- 2026-12-31 · Pooled flow and volume improved but rise timing and second-half support failed. No candidate advanced.

[Evidence and original files](https://tripofisch.com/sturgeon/lab-notebook/cache-passage-20261231.html#evidence) · [Record](https://tripofisch.com/sturgeon/lab-notebook/records/cache-passage-20261231.json)
