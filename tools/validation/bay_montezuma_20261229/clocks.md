# One label difference, two separate clocks

[NOAA at Port Chicago](https://tidesandcurrents.noaa.gov/stationhome.html?id=9415144)
provides six-minute water levels with explicit GMT, local standard time
and local civil time options. We used only verified values with all
four [data flags](https://api.tidesandcurrents.noaa.gov/api/prod/responseHelp.html)
clear. At two dates the 11 samples in a UTC hour, including both
endpoints, matched both local queries exactly. The summer clock
difference was seven hours civil and eight standard. In November
both were eight.

The water-level delay at Collinsville should change gradually with
hydrologic conditions. It jumped by almost exactly an hour at the end of
daylight saving when we read the CDEC **CSV** as fixed standard time.
The paired **JSON** service had different labels on those same observations.

2026 start | CSV with fixed UTC−8 | CSV with Pacific daylight rules | JSON with fixed UTC−8
---|---:|---:|---:
Aug 19 | 112.8 min | 53.0 min | 53.2 min
Sep 3 | 112.3 | 52.4 | 52.6
Oct 3 | 113.1 | 53.1 | 53.1
Oct 18 | 112.8 | 52.8 | 52.8
Nov 2 | 53.1 | 53.1 | 53.1
Nov 19 | 52.8 | 52.8 | 52.8

Each row is the estimated delay of the 12.42-hour water-level component
relative to Port Chicago. The compared windows retain common observations
across the fixed offsets in each test. A few endpoint differences across
formats affect the harmonic estimates slightly.

## What is actually in Sturgeon

The [CDEC adapter](https://github.com/TripoFisch/FischerDeltaModelReturns/blob/d4fb95abab589f11f09d7b3989f2552fe0bf83df/python/fdmr_adapters/cdec.py)
calls JSONDataServlet. Both fetch paths read the JSON date field at fixed
UTC−8 before screening values and storing observations.
[The assimilation reader](https://github.com/TripoFisch/FischerDeltaModelReturns/blob/d4fb95abab589f11f09d7b3989f2552fe0bf83df/python/fdmr_runner/assimilation.py)
uses this data path. The evidence compares current CDEC outputs with
the two original read-only gauge databases, without changing timestamps
or adding observations.

In the four warm-clock windows all 32 stream comparisons required +60
minutes to find the identical JSON reading on the CSV clock. In the two
November windows all 16 required zero. All 63,222 observations on the
three-offset common support agreed exactly at the indicated differences.
At the three primary conductivity stations, 21,005 of 21,005 archived
observations matched at **zero** JSON shift in 16 supported comparisons.
The remaining two were both on November 19. Roaring River had 318
common samples against the 400 required. National Steel had no archived
readings. Missing values are not a clock discrepancy.

The paired CLL and CSE conductivity series use separate instruments.
Their 12.42-hour phase differences were about 0–5 minutes in the three
supported summer-clock starts and 13–14 minutes in the November starts.
October 3 lacked sufficient half-hour observations for a phase estimate.
National Steel discharge has a varying phase under changing gate
operations. The observations themselves agree between formats at the
reported clock offsets. Phase alone would not have established that.
No evidence here changes the timing of a live EC analysis or forecast.

The **newly collected CSV** stage and flow controls for this gate study
need the corrected observation clock. The separate operating spreadsheet
remains ambiguous. It must keep both clock assumptions. The recent error
was in a research comparison and the original findings remain visible.

## Reproduction

Use the isolated environment described in the [operating guide](operations.md).
Online retrieve public data with fetch_port.py and fetch_labels.py. The
URLs and individual SHA-256 values are recorded in clock-source-pairs.json.
Then restore only the read-only model packages for the offline comparisons.

```sh
python -Bu gate_clock.py gauges
python -Bu compare_labels.py
# After the six no-edit control runs
python -Bu gate_clock.py model
```

CDEC query times can differ from the labels in the returned JSON.
The corrected research comparison requests exact civil-time bounds and
filters returned JSON records to the original UTC test window. The repeated
local clock at the November switch is unambiguous only after filtering.
The data service can be revised. A changed receipt is a new dataset.
