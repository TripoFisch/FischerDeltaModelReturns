# Can a smaller water model carry salt and temperature through the next twelve hours?

[Sturgeon lab notebook](https://tripofisch.com/sturgeon/lab-notebook/bay-pressure-march-20261231.html) · Bay and coastal interfaces · 2026-12-31 · completed

Four vertical groups carried the original forecast’s salt through the eastern Bay more accurately than a single depth mean. The added groups lost a little in San Pablo Bay. Across the shallows their temperature stayed too warm.

## Question

How much of the original forecast can a smaller model preserve over twelve hours, and where does carrying more of the vertical structure help?

## Method

Follow the issued San Francisco Bay Operational Forecast System water levels and currents from 07:00 to 19:00 UTC on 31 December 2026. Initialize from its first salt and temperature fields. Compare three separate four-hour runs as well as an uninterrupted twelve-hour run. No later salt or temperature enters the solver.

Combine original faces joining the same pressure volumes. Compare net flow, simultaneous opposing currents and bounded corrections for numerical spreading. Move water through one, two or four depth groups. Record all unmatched water and scalar contributions.

Repeat with the same 2,108 steps. Compare each prediction with holding its initial value. Separate the results on banks and in the interior and split the temperature discrepancy into a mean shift and spatial variation.

## Measured

Root mean square differences from the source forecast in practical salinity units and degrees Celsius, weighted separately by water volume and plan area. The 6,916 completely supported volumes cover 1,870 square kilometres.

Water transfers between pressure volumes and depth groups, signed adjustments due to unresolved sources or storage, changes in scalar amounts and the incidence of new local extremes.

## Results

After twelve hours the volume-weighted salt difference was 0.427 holding the original state, 0.351 with one moving group, 0.213 with two and 0.178 with four. In the interior of Suisun Bay and Carquinez Strait it fell from 2.096 with one moving group to 0.567 with four. The gain persisted after removing contacts with the original boundary.

In the San Pablo survey corridor the salt difference rose from 0.078 with one group to 0.081 with four. A bounded correction helped here, but with one group it increased the overall difference from 0.351 to 0.553.

Across supported water the volume-weighted temperature difference was 0.125°C with one group and 0.134°C with four, compared with 0.160°C held. When each square kilometre counted equally, holding temperature beat all three matched moving alternatives.

In 31 shallow San Pablo volumes the four-group calculation missed temperature by 0.425°C against 0.274°C held. The mean shift of 0.418°C too warm accounts for 97% of the squared discrepancy. Deep water had much less of that common shift.

After accounting for unresolved water, all scalar ledgers balanced within five parts in a trillion. A small water test caught a mistaken expectation about cancellation. A profile hash initially compared two different depth representations. Checking each representation separately preserved the original scores. All eight reports reproduced byte for byte.

## Physics

Four depth groups better preserved the evolving eastern salt field. Shoreline water budgets and the losses in San Pablo limit transfer to other reaches.

## Prediction

No gauge or independent forecast skill was measured.

## Decision

Keep four-group transport for further eastern tests, retain the one-group San Pablo control and check shallow heat exchange and water storage before changing forecasts.

## Limitations

The same NOAA forecast supplied both the currents and the numerical reference. One issue and overlapping geographic masks cannot establish performance against observations or a competing model.

Absolute water adjustments totalled 4.29% of the supported starting volume, 41.66% in shallow San Pablo and 86.23% along domain boundaries. The actual composition of this water, turbulent mixing and heat inputs remain uncertain.

## Reproduction

Use the frozen receipts and commands in the reproduction guide. The offline check reads all eight reports. Sixteen small tests include explicit failure cases and conservation checks.

## Record history

- 2026-12-31 · Registered the evolving tracer and constant-field controls at 2026-12-31T11:24:38+00:00.
- 2026-12-31 · Registered a storage-curve correction after a failed ramp expectation, plus layer transfer after the broad salt loss at 2026-12-31T11:28:33+00:00.
- 2026-12-31 · Registered same-clock controls, unresolved water and temperature error attribution at 2026-12-31T11:34:03+00:00.
- 2026-12-31 · Completed the transfer tests at 2026-12-31T11:40:29+00:00. All numerical reports repeated, including the corrected paired identities. Kept the numerical and thermal losses in the record. No operational change.

[Evidence and original files](https://tripofisch.com/sturgeon/lab-notebook/bay-pressure-march-20261231.html#evidence) · [Record](https://tripofisch.com/sturgeon/lab-notebook/records/bay-pressure-march-20261231.json)
