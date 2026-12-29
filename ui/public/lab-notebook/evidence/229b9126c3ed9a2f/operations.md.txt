# Montezuma Slough operating records and National Steel discharge

Read the [California DWR operations ledger](https://data.cnra.ca.gov/dataset/e76622ca-b6e9-4e78-a08e-deb9580d49b3/resource/265729e9-4ac0-469e-828b-2564ac077689/download/smscg-log.xlsx)
through the [agency catalogue](https://catalog.data.gov/dataset/suisun-marsh-salinity-control-gates-log).
[The summer announcement](https://water.ca.gov/News/Blog/2026/Jul-2026/State-Water-Project-Balances-Water-Supply-and-Environment-as-Operations-Shift-with-the-Season)
described a 60-day action starting July 1. The later workbook reports that
tidal operation continued until September 8. A published intention is
information potentially available to the forecast. The actual later
record is useful only for a reconstruction. Neither gives an exact
delivery time to this model.

The workbook gives the three gates individually. Excel dates contain
no time zone. The metadata and matching station pages do not independently
tie this Excel log to daylight or standard time. Here are both conversions.
“Different” means a disagreement over **which mode was in effect**
(operating on tides, fully open, or closed). A particular gate can be
shut for part of a tidal cycle even when the mode agrees. A nominal
opening fraction is a separate quantity.

2026 start | 5-minute steps | Different if standard | Different if daylight-aware
---|---:|---:|---:
Aug 19 | 4,032 | 865 | 865
Sep 3 | 4,032 | 3,491 | 3,503
Oct 3 | 4,032 | 0 | 0
Oct 18 | 4,032 | 550 | 562
Nov 2 | 4,032 | 3,337 | 3,337
Nov 19 | 3,984 | 2,200 | 2,200
All | 24,144 | 10,443 | 10,467

In the two August failures, gate 1 alone was unavailable for a combined
61 hours 44 minutes. This corresponds to 741 sampled steps, using
an endpoint convention. On both sides of the events, the input treated
the three radial openings together with a fixed 0.667 forward fraction.
That is consistent with an equivalent two-gate capacity during the
failures. It cannot establish how many physical gates the source intended
to represent. For 3,337 steps in the November 2 window the radial
input was closed while the ledger described tidal operation. The boat
lock was still available to the simulation. The input for an open lock
does not establish the width of the fish passage in the field.

## Where the measurements fit

The model flows from Collinsville on reach 436 toward 511, then 512.
Its three 36-foot gates are at the 512 outlet. Junction 418 connects to
513 and then the remainder of the marsh. The Roaring River monitor
([MSL](https://cdec.water.ca.gov/dynamicapp/staMeta?station_id=MSL))
is represented 100 feet before the outlet. A separate test checks
which side it samples. At National Steel
([NSL](https://cdec.water.ca.gov/dynamicapp/staMeta?station_id=NSL)),
the comparison position is 12,967 feet along 513. Its discharge can
differ from the water crossing the gate because channel storage changes.
[Collinsville](https://cdec.water.ca.gov/dynamicapp/staMeta?station_id=CSE)
samples the main river. The earlier coordinate audit found a second
program using the same pin. Only CSE counts here.

Use CDEC archive timestamps as fixed UTC−8 throughout, consistent with
the Sturgeon CDEC adapter. This convention does not settle the Excel
clock. Use the 15-minute events, observed time equal to timestamp,
blank data flags and independent physical range screens. National Steel
discharge has two missing or invalid values in August and 104 in the last
window including issue stamps. See the raw CSV receipt for the remaining
sites and sensors. Sensors 20 and 21 may use the same acoustic meter.
Agreement of velocity and rated discharge is a consistency check only.

The [2018 diversion study](https://doi.org/10.1371/journal.pone.0234673)
used National Steel velocity to estimate volume passing through the marsh.
The August 2 through September 7 comparison here serves as an independent
check on orientation only. It is not a comparison against a new solver.

## Reproduction

Use the previous Bay hybrid environment and six freshly generated,
integrity-checked private case caches. Set ROOT, RESEARCH, VAL, POOL
and the dependency search paths as in its reproduction guide. In a
clean research copy append the following shell commands. Use a separate
public download step without access to model archives. The current field
files are mutable. The results here depend on the dates and hashes in
the receipts. The published log extract includes both converted epochs.

```sh
export HY="$SS"
export SS="$VAL/bay_montezuma_20261229" MC="$RESEARCH/build/montezuma"
export PYTHONPATH="$SS:$PYTHONPATH"
mkdir -p "$MC"
cd "$SS"
curl -fsSL 'https://data.cnra.ca.gov/dataset/e76622ca-b6e9-4e78-a08e-deb9580d49b3/resource/265729e9-4ac0-469e-828b-2564ac077689/download/smscg-log.xlsx' -o "$MC/smscg-log.xlsx"
curl -fsSL 'https://cdec.water.ca.gov/dynamicapp/req/CSVDataServlet?Stations=NSL&SensorNums=20&dur_code=E&Start=2018-08-02T00%3A00&End=2018-09-08T00%3A00' -o "$MC/2018.csv"
for s in NSL MSL BDL CSE
do
    curl -fsSL "https://cdec.water.ca.gov/dynamicapp/staMeta?station_id=$s" -o "$MC/$s.html"
done
python -Bu fetch_stations.py
# Restore read-only access to the six private packages offline.
python -Bu gate_audit.py
python -Bu gate_direction.py
```

The two original packages and generated caches are private. The audit
writes source identifiers, positions, masks, rule settings and hashes.
The orientation check needs the public records and cleaned extracts.
The individual input time series are not redistributed. Dynamic station
page hashes can change even if the coordinates remain the same.
