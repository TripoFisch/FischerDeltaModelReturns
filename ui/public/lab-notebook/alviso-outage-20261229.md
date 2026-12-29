# Was the A8 instrument missing for the day or the whole season?

[Sturgeon lab notebook](https://tripofisch.com/sturgeon/lab-notebook/alviso-outage-20261229.html) · Bay and coastal interfaces · 2026-12-29 · completed

The short 2016 feeder inventory missed data later in the summer. The recovered readings still did not support a full two-week lookback for a July 2016 forecast.

## Question

Does a blank 12-hour inventory at the A8 feeder hide usable 15-minute records elsewhere within the two already chosen windows?

## Method

The 15 July 2016 feeder inventory returned zero rows, while the corresponding 2017 request lists temperature, conductance and turbidity. Both complete 42 day discharge requests returned zero rows. The paired inventory method selected only discharge at the feeder and temperature in the slough. It used eight of the twelve permitted calls.

Use the last four calls to check the exact same July 1 to August 12 UTC windows at the feeder for temperature (00010) and specific conductance (00095). Keep all 2017 values sealed. This extends the inventory support rule. Do not change the dates, inspect other stations, seek alternative parameter codes or exceed twelve calls. Confirm units, approved coverage, flags and the duration of the gap. Compare the two sites for temperature only if the support test allows it.

## Measured

Keep the original inventory failure visible. A longer matching series needs the same 80% primary support threshold and clocks. A separate temperature record cannot become discharge or gate-operation evidence.

## Results

The second request design stayed within the original cap of twelve public calls. Feeder temperature support was 0, 787 and 1,330 of 1,344 bins in the three 2016 blocks. Conductance had 0, 787 and 1,327.

In 2017 feeder temperature had 1,344, 1,320 and 1,324 bins. Conductance had 1,344, 1,101 and 193. A usable 2017 temperature record did not imply comparable conductance coverage.

## Physics

A short inventory can misclassify an intermittently sampled instrument.

## Prediction

No 2016 feeder launch qualified. Use 2017 only for the previously reserved test.

## Decision

Keep the incomplete windows documented and the same support limits for both instruments.

## Limitations

A failed archive inventory can be caused by an outage, agency publication support or separate field quality controls. A blank response does not establish a physical failure.

A physical model test cannot authorize an operational change. No deployment.

## Reproduction

Run quickcheck.py for the compact numerical audit, then use the linked replay guide for the complete computation. The input index distinguishes historical publications, station files and code identities.

## Record history

- 2026-12-29 · Registered hypotheses, calendar and acceptance rules before the calculation.
- 2026-12-29 · Keep the incomplete windows documented and the same support limits for both instruments.

[Evidence and original files](https://tripofisch.com/sturgeon/lab-notebook/alviso-outage-20261229.html#evidence) · [Record](https://tripofisch.com/sturgeon/lab-notebook/records/alviso-outage-20261229.json)
