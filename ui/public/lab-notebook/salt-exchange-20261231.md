# Can a forecast separate salt supply from recurring tidal exchange?

[Sturgeon lab notebook](https://tripofisch.com/sturgeon/lab-notebook/salt-exchange-20261231.html) · Forecast scoring · 2026-12-31 · completed

A tide fitted to past station readings plus slow modeled change cut Delta error. The upper end of salinity in the Bay got worse.

## Question

Do slow supply, a bounded mixing fraction or phase analogues help measured salt more than adjusting only the initial level?

## Method

We tested a starting correction, separate tides and slow supply, a bounded mixture and station analogues using the same publication histories and verifying measurements as the river trial. The protocol links the Rhine–Meuse and Delaware Bay studies.

We compared the issued model, a constant reading and DSM2 on common Delta targets. Bay salinity outside the Delta was a separate transfer test.

## Measured

Median across stations of each station’s root mean square error against measured values in its own units. Each candidate uses the same measured pairs as the control. Summary tables also give overall mean absolute error and station win counts.

## Results

For the 1,890 complete-window pairs at two Delta salinity stations, errors were 2.771 PSU issued, 2.797 DSM2, 0.757 holding steady and 0.516 with the tide and slow trend. That estimate beat holding steady at both stations.

For 21,267 pairs at 23 conductivity sites, the respective errors were 87.146, 86.234, 51.998 and 26.636 µS/cm. The tide and trend estimate beat a constant reading at 16 sites and DSM2 at 17.

All four estimates passed the initial Delta screen. At the single Bay salinity transfer station all four failed the high-end check. The tide and trend estimate increased high-end error to 2.36 times the issued value.

## Physics

The screen does not distinguish a correction to the simulated salt supply from a skilled local gauge baseline. No channel state was updated.

## Prediction

The two-gauge result is encouraging but it uses snapshots captured by publication. The nominal model clock may precede some fetches.

## Decision

Audit collection dates and remove each signal in turn before considering an independent forecast.

## Limitations

These forecasts span December 2026 and several software releases. Forecasts share targets. Station error is not a measure of water or salt balance. The dates have been studied before, so this is a development check.

The raw frozen station snapshots and issue receipts remain private. No sealed evaluation dates were used.

## Reproduction

Work from this revision with the repository Python package and NumPy. Put the river_memory_20261231 and salt_provenance_20261231 directories on PYTHONPATH. Use the unmodified Dec 31 midnight UTC station and forecast archive.

Run predict.py with the ledger directory and an empty output path. Run assess.py with that forecast file, the observation SQLite file and a new results folder. Verify the SHA-256 in support.json before comparing station and summary tables.

## Record history

- 2026-12-31 · Registered measurements, controls, mechanisms and decision rules before scoring candidates.
- 2026-12-31 · Audit collection dates and remove each signal in turn before considering an independent forecast.

[Evidence and original files](https://tripofisch.com/sturgeon/lab-notebook/salt-exchange-20261231.html#evidence) · [Record](https://tripofisch.com/sturgeon/lab-notebook/records/salt-exchange-20261231.json)
