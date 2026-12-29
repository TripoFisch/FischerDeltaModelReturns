# Was the A8 instrument missing for the day or the whole season?

Does a blank 12-hour inventory at the A8 feeder hide usable 15-minute records elsewhere within the two already chosen windows?

## Design

The 15 July 2016 feeder inventory returned zero rows, while the corresponding 2017 request lists temperature, conductance and turbidity. Both complete 42 day discharge requests returned zero rows. The paired inventory method selected only discharge at the feeder and temperature in the slough. It used eight of the twelve permitted calls.

Use the last four calls to check the exact same July 1 to August 12 UTC windows at the feeder for temperature (00010) and specific conductance (00095). Keep all 2017 values sealed. This extends the inventory support rule. Do not change the dates, inspect other stations, seek alternative parameter codes or exceed twelve calls. Confirm units, approved coverage, flags and the duration of the gap. Compare the two sites for temperature only if the support test allows it.

## Evidence and decision

Keep the original inventory failure visible. A longer matching series needs the same 80% primary support threshold and clocks. A separate temperature record cannot become discharge or gate-operation evidence.

## Calendar and protection

Sturgeon 2.1.3. Use the isolated local Proxmox guest, one CPU and 3 GiB. Read only public historical 2016–17 measurements and agency documents in this study. Remote data collection is limited to 12 scoped HTTPS calls to USGS within 10:55–11:25 UTC on 29 December 2026, separated by at least 8 seconds, stopping on any quota indication, and at most one public USGS synthesis report. Numeric processing is offline. Keep originals private, and never use 2025, C97, protected data, operational state, website or production resources.

## Limits

A failed archive inventory can be caused by an outage, agency publication support or separate field quality controls. A blank response does not establish a physical failure.
