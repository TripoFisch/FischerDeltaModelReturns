# Do incoming rivers repeat a daily cycle instead of accumulating heat?

[Sturgeon lab notebook](https://tripofisch.com/sturgeon/lab-notebook/delta-temperature-rhythm-20261230.html) · Bay-Delta water pathways · 2026-12-30 · completed

Repeating just the measured daily temperature cycle improved all six inflow means and every start. The improvement was 3.6% overall at the inputs. A transport test was still needed to tell whether that helped the interior.

## Question

Can repeating only the measured cycle improve the upstream temperatures without the heat forecast's drift?

## Method

Test a prior daily harmonic, two harmonics, observed hourly means and a heat calculation that replaces water over one day.

## Measured

Paired observations at the six temperature sources against the same constant water estimates.

## Results

The primary daily harmonic reduced equal-station and date root mean square error from 1.030 to 0.993 °C across 38,581 readings. The first week dropped from 0.849 to 0.791 and the second from 1.157 to 1.131 °C. All seven date omissions preserved at least 0.023 °C of average improvement.

The largest mean improvement was at Vernalis, from 1.252 to 1.160 °C. Freeport improved from 0.965 to 0.953 °C, with September 18 nearly unchanged.

The daily rhythm and both related alternatives had enough history on 38 of 41 scored station and start pairs. Eight individual pairs worsened with the daily method, including a 2.5% increase at Vernalis on October 18.

Using both harmonics scored 0.992 °C and hourly bins 0.994 °C. Both passed the source tests. Explicit daily replacement in the prior heat estimate scored 0.990 °C overall but increased September 18 Freeport error by 18.4%.

## Physics

A repeatable water temperature cycle can persist when the river is continually replacing the water. The observed cycle does not determine a parcel's residence time.

## Prediction

The daily, two-cycle and hourly methods passed the upstream checks. The replacement estimate failed the Freeport safeguard despite a slightly smaller overall error.

## Decision

Advance the three measured cycles to a full heat transport replay. Keep the one-day replacement assumption out of that test.

## Limitations

Seven reused development starts with reconstructed hydrology and later retrievals. These are retrospective tests, with weather and water support through hour 334 or 332. No protected period was opened.

The same early measurements defined the cycle and the earlier constant. Three sparse histories kept the constant. The methods cannot infer changes in reservoir releases or the weather along an upstream reach.

## Reproduction

Follow the linked guide from the project root. Use the frozen archive and trusted replays for numerical reproduction. The synthetic and table checks run without private inputs.

## Record history

- 2026-12-30 · Registered before evaluation.
- 2026-12-30 · Advance the three measured cycles to a full heat transport replay. Keep the one-day replacement assumption out of that test.

[Evidence and original files](https://tripofisch.com/sturgeon/lab-notebook/delta-temperature-rhythm-20261230.html#evidence) · [Record](https://tripofisch.com/sturgeon/lab-notebook/records/delta-temperature-rhythm-20261230.json)
