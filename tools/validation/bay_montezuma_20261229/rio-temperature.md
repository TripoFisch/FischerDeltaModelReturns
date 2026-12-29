# Replaying the summer temperature condition

## What the agencies say

- [The July 2, 2026 major amendment, condition 9.1.3, page 15](https://nrm.dfg.ca.gov/FileHandler.ashx?DocumentID=239621#page=15) sets the 2026 rule. Summer action begins upon the three-day salinity trigger at Beldon Landing or by July 1. After 60 days, continuation depends on a three-day Rio Vista temperature below 20 °C, with October 31 as an end date. This is the minimum required action. Other decisions can keep a gate in the same regime.
- [CDFW's consolidated A4 permit](https://nrm.dfg.ca.gov/FileHandler.ashx?DocumentID=249617#page=2) dates the A3 change to July 2 and repeats that 2026 provision on page 106. Page 8 describes the boat lock remaining open for fish passage except for temporary changes for vessels. [November 18 vessel passage hours](https://dbw.parks.ca.gov/pages/28702/files/20261117_smscg_boat_lock_hours_update_notification.pdf) do not specify the state of the hydraulic opening.
- [The agency log](https://data.cnra.ca.gov/dataset/e76622ca-b6e9-4e78-a08e-deb9580d49b3/resource/265729e9-4ac0-469e-828b-2564ac077689/download/smscg-log.xlsx) records July 1 tidal operation, September 8 opening, October 26 resumption of tidal control and November 25 opening. The ledger does not state the cause of each transition. Its clock is unresolved between Pacific standard time and local civil time. Both are compared.
- [DWR's summer-fall synthesis](https://www.water.ca.gov/-/media/DWR-Website/Web-Pages/Programs/State-Water-Project/Endangered-Species-Protection/SFHA-Synthesis-Report-Final-Version.pdf#page=137) used [RVB](https://cdec.water.ca.gov/dynamicapp/staMeta?station_id=RVB) as a Rio Vista water-quality reference. It does not identify the operator's actual control instrument. Use [RIV](https://cdec.water.ca.gov/dynamicapp/staMeta?station_id=RIV), a nearby satellite-linked feed, as a sensitivity test. The two cards show separate telemetry paths. They do not prove independent sensors.

Use the calendar constraints in [the trigger plan](rio-temperature-plan.md).
The operation log was known in advance. This study tests whether public
temperature records and the amended rule provide a mechanism and possible
forecast input for that date. It cannot establish why a particular operator
changed the gates.

## Reproduction

Retrieve only the station cards and the August 5 to September 17, 2026
measurements in isolated networked scratch. Run the rest offline with
the prior six verified hydraulic controls and log.

```sh
python -Bu fetch_temperature.py
python -Bu rio_trigger.py
python -Bu rio_cutoff.py
```

The [derived daily data and evidence](temperature-result.json) retain
request URLs, hashes, support, response times and daily values. Public
records may be revised. The separate [cutoff check](temperature-cutoff.json)
repeats every decision after deleting readings at or beyond the issue.
No station arrival receipt exists. A late reading could still change a
decision in practice.

## Methods and limits

Quarter-hour samples on a day run from midnight inclusive to the next
midnight exclusive. Fixed Pacific standard time and local civil time are
kept separate. The daily observation dated August 6 is treated as a
check only. Over 42 complete days, assigning each daily value to the
day **beginning** at its date agreed with the event aggregate to a
mean absolute difference of 0.013 °C for sensor 25 and 0.029 °C for 146.
The previous day convention differed by 0.168 °C for each. Neither
daily feed supplies an issue value.

The 60 days are counted from July 1 as whole dates. The first eligible
switch is at the beginning of August 30. The DWR log places the July 1
start at 00:01. A minute makes no difference to the observed crossing
more than a week later. Fully open on the seasonal schedule still assumes
a functioning structure. No sensor in this check measured gate positions.

* **Last** uses yesterday's water temperature.
* **Trend** uses seven completed days to estimate a daily rate by
  least squares. It projects that rate for the next day, then halves
  the daily change every three days.
* **Front** uses the difference between the newest and previous three
  completed daily means, divided by three. It applies this rate for three
  days and then holds the resulting temperature.

All three methods use trailing means over three consecutive calendar days
to determine a crossing. The separate rolling sensitivity updates every
quarter hour or hour. The literal 20 °C test is strict. A reading exactly
at that value cannot trigger. The ±0.2 °C perturbation tests sensitivity.
The actual instrument accuracy remains unknown. Beldon Landing's salinity did not
need to be reconstructed for initiation because July 1 had already
passed and the ledger confirmed the action. July 1, the September
transition and the 2026 rule must never be hardcoded as a future-year
controller.
