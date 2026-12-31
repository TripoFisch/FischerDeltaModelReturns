# Can an observed supply difference persist through a second wave?

[Sturgeon lab notebook](https://tripofisch.com/sturgeon/lab-notebook/river-residual-20261231.html) · Forecast scoring · 2026-12-31 · completed

At Vernalis, preserving the flow balance and accepting only changes that agreed across travel times beat CNRFC’s error by 5.9% over the shared duration. The same rule hurt the Feather. Holding was still closer than either over the shared Vernalis period.

## Question

Can pre-start flow and forecast changes preserve the first wave and improve later discharge at both the San Joaquin and lower Feather outlets?

## Method

We preserved the last observed flow difference between the upstream sum and the outlet, then tested four treatments over the whole available forecast. One kept existing input joins. A second applied only agency changes at the inlets. A third transmitted a fraction of those changes. A fourth accepted only changes that all three travel times agreed on, after accounting for ordinary fluctuations.

Each treatment used the additional tributary distances, including the last 9.73 km below Marysville on the Yuba. We used 26 original starts per basin, previous observation histories and identical static section rules. We never used the competing outlet prediction as an input. Four physical checks and 143 earlier control groups reproduced. An initial verification report stopped when half-day checks were absent from its index. We added those same earlier time windows before reading new scores.

## Measured

Root mean square, absolute and signed discharge errors in m³/s, support counts, paired first-day and available provider windows, actual quarter-hour observations, full-horizon launch wins, and common worst-observation sensitivity.

## Results

The agreement method at Vernalis passed all of that station’s prespecified gates. On 3,563 matched hours over 17 completed provider windows it gave 3.024 m³/s against CNRFC at 3.213, improving 9 of 17 starts. Mean absolute errors were 1.947 and 2.082. Holding the last reading gave 2.860 root mean square error. On 562 common first-day hours, agreement scored 0.960 against CNRFC at 1.329 and holding at 0.995. It beat CNRFC on only 9 of 25 individual first days.

Over 12 full Vernalis runs the agreement result was 15.414 against the earlier branch at 18.218 and holding at 15.503. Its mean absolute error fell to 2.222 against 2.603 for holding. It won 8 full starts. First-day error on unedited quarter hours barely improved over holding, 11.424 against 11.426. The two suspect readings remain in the primary scores. Excluding them diagnostically gave 2.273 against holding at 2.933 for the longer periods.

On the Feather, the agreement method raised the 14-day error from 11.303 to 13.137. Even the best of these four alternatives on that measure scored 12.917. Agreement increased first-day error from 5.452 to 7.916. Every new treatment missed at least one Feather gate. No shared rule passed.

## Physics

A persistent withdrawal, storage difference or missing inflow can change the observed level of discharge without changing an incoming wave by that same amount. Carrying that residual across the whole horizon helped Vernalis. The calculation does not identify which physical process supplied the difference.

## Prediction

The Vernalis candidate merits an independent start. The comparison is an archived research replay with CNRFC inputs at upstream gauges, using no Vernalis agency forecast to drive the estimate. It does not establish a public-model victory. The Feather still favors a shorter correction.

## Decision

Retain the agreement method only as a Vernalis research lead. Reject deployment and preserve the earlier prospective Feather forecasts. Seek independent dates, flow regimes, measured reach gains and losses, and a storage accounting.

## Limitations

Each basin shares earlier development dates and overlapping measurements. Persistent residuals can be correct for a quiet reach and wrong after a large release. No regional routing choice was made.

Static area relationships use earlier surveys in an archive refreshed later. The held forecast still beat both the model and agency on root mean square error over the agency span. The signed bias also favored CNRFC, −0.019 versus +0.757 m³/s.

## Reproduction

Run the commands and checks in README.md using the private Feather, Vernalis and provider archives. Read checks.json for every rejected gate, and the separate native-clock and raw comparisons in summary.csv.

## Record history

- 2026-12-31 · Registered the protocol before opening new results.
- 2026-12-31 · Retain the agreement method only as a Vernalis research lead. Reject deployment and preserve the earlier prospective Feather forecasts. Seek independent dates, flow regimes, measured reach gains and losses, and a storage accounting.

[Evidence and original files](https://tripofisch.com/sturgeon/lab-notebook/river-residual-20261231.html#evidence) · [Record](https://tripofisch.com/sturgeon/lab-notebook/records/river-residual-20261231.json)
