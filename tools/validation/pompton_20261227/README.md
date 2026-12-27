# How much river was missing above Little Falls?

**The Pompton Plains gauge drains 355 of the 762 square miles above
Little Falls.** The [earlier forecast test](../green_passaic_20261227/README.md)
used only changes at Chatham on the Passaic. Chatham covers 100 square
miles. The area comparison shows why the Pompton is worth checking.
It cannot tell us what proportion of the flow or forecast error came
from that branch.

The [source screen](protocol.md) was registered on December 27, 2026,
at `68beb78f869f153742be27a519d3bf39f9c14b03` before examining new tributary data.
No forecast errors were scored and no operational changes were made.

## Which flows could we combine?

[USGS station descriptions](https://pubs.usgs.gov/wdr/1977/nj-77-1/report.pdf#page=95)
place Pompton Plains below the headwater confluence. The Pompton enters
the Passaic at [Two Bridges](https://pubs.usgs.gov/wdr/WDR-NJ-02-3/pdf/wdr02-3.pdf#page=145)
between Pine Brook and Little Falls. The [USGS inventory and NOAA river
order](gauges.json) show the following drainage areas in square miles.
The [NOAA forecast location list](https://water.noaa.gov/about/partner-fim-locations)
and the [station records](upstream.json) link the forecast and measurement
identifiers.

| River and location | USGS | NOAA | Area | Use in a future comparison |
| --- | --- | --- | ---: | --- |
| Passaic near Chatham | 01379500 | CAMN4 | 100 | Upstream of Pine Brook |
| Passaic at Pine Brook | 01381900 | PINN4 | 349 | Includes Chatham |
| Ramapo at Pompton Lakes | 01388000 | PPTN4 | 160 | Within Pompton Plains basin |
| Pequannock at Macopin | 01382500 | MCPN4 | 63.7 | Within Pompton Plains basin |
| Wanaque at Wanaque | 01387000 | WNQN4 | 90.4 | Within Pompton Plains basin |
| Pompton at Pompton Plains | 01388500 | PPPN4 | 355 | Separate from Pine Brook |
| Pompton at Two Bridges | 01389000 | Unverified | 379 | No matched forecast established |
| Passaic below the junction | 01389005 | Unverified | 740 | Already includes both branches |
| Passaic at Little Falls | 01389500 | LTFN4 | 762 | Verification target only |

Pine Brook and Pompton Plains together cover 704 square miles. Another
58 lie outside those two basins. Pumping, storage and travel time
can also change delivered flow. Never add the three smaller headwater
forecasts to Pompton Plains. NOAA lists Midwood downstream on the
Pompton, but its station metadata gave no USGS match and the archive
check found no forecast rows there. Singac is on the Passaic below
the junction. Using it alongside the two branches would double count
water. Among the verified stations, Pompton Plains was the furthest
downstream usable tributary forecast.

## Did an older forecast still cover the next 48 hours?

Rarely. We took the first daily Little Falls forecast and looked for
the latest tributary forecast issued 6–36 hours earlier. We checked
the [Iowa State archive](https://mesonet.agron.iastate.edu/request/hml.php)
for flow in thousands of cubic feet per second at consecutive six-hour
times. We did not turn forecast heights into flows.

| 2026 period | Planned starts | Passed | Too short | Invalid target | Invalid tributary | Required |
| --- | ---: | ---: | ---: | ---: | ---: | ---: |
| October and November | 61 | 6 | 54 | 1 | 0 | 30 |
| December 14–23 | 10 | 3 | 6 | 0 | 1 | 6 |

The November 23 target and December 23 input failed the time-series
checks. Most valid curves still covered at least 44 hours. [Each issue
and cutoff](support.json) is recorded. Independent text bulletin
queries for December 14–15 returned no HMLPHI or HMLRHA record. Archive
issue times do not prove when the earlier runs arrived at Sturgeon.
The December clocks match the [earlier paired study](../green_passaic_20261227/later-pairs.json).

**Stop the 48-hour comparison.** Both periods missed the required
coverage. A shorter question would require a separate study. There
is no evidence here of a win over holding or an issued competitor.

## Reproduction

Use Python 3.11 or newer from this directory. Both commands run
offline on the checked inputs. The [tests](../../../python/tests/test_pompton.py)
also cover insufficient horizons and later malformed issues.

```sh
python tributaries.py
python basin_order.py
```

To repeat the raw extraction, pass the original capture directory to
tributaries.py and use `basin_order.py --raw AREAS ORDER` with the USGS
and NOAA directories. Each has a fetch.jsonl receipt for each named
file, including its URL, hash and retrieval time. The ten December
target issues come from the [earlier input file](../green_passaic_20261227/later-inputs.json).
Keep later retrievals separate as agency data can change.
