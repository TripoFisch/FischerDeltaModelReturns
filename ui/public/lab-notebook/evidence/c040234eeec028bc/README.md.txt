# What can be established about New Hope drainage in 1986?

We know how the flood got in. The records checked here leave the exit unresolved. A tempting count of four possible outlets fails a basic distance test. The decline in stored water is of a plausible scale for emergency dewatering elsewhere in the Delta, but it cannot tell us which process removed it.

Read the [initial question](plan.md), [comparison design](design.md), and [follow-up on downstream stage](boundary.md). These are historical diagnostics. No pump was added, no calibration or default changed, and no flow was deducted from the model.

## Timing and infrastructure

[California DWR Bulletin 69-86, PDF p. 82](https://cawaterlibrary.net/wp-content/uploads/2023/06/Bulletin_69-86.pdf#page=82) reports the February 20 Mokelumne levee breach at Thornton and subsequent failure of the railway embankment that briefly held the floodwater. The [North Delta account and Figure 2-4](https://www.waterboards.ca.gov/waterrights/water_issues/programs/bay_delta/wq_control_plans/1995wqcp/admin_records/part05/315.pdf#page=55) corroborate widespread inundation. The [prior event record](../new_hope_events_20261230/README.md) links the DWR failure inventory. Searches under Thornton, New Hope Tract and RD 348 for closure, pump-out, drainage and levee repair did not produce a dated pump log, operating sequence, diversion ledger or measured outfall discharge for this episode. These searches do not rule out paper or district archives.

The December 1997 [Sacramento River Delta Historical Society newsletter archive](https://www.srdhs.org/projects.html), page 4, also surfaced a secondary account of planned emergency pumping on nearby Tyler Island during the same event. The archive had a TLS hostname mismatch on direct access, and the plain document link returned HTTP 410. It describes planned capacity on a different tract, so no amount or operating rate from that lead enters this comparison.

The [2018 county review, pp. 6-1 and 6-6 to 6-8](https://www.sjlafco.org/files/bd11de692/selected-reclamation-districts---march-2018.pdf#page=101) describes three Mokelumne stations and one on Beaver Slough. Its June 2017 engineering exhibit shows a network of canals. It does not establish which pumps existed, ran or were bypassed in 1986. The 9,407-acre district figure differs slightly from the roughly 9,300 acres indexed in the [district emergency plan, p. 8](https://sjmap.org/oesfcm/eops/RD%20348%20New%20Hope%20EOP.pdf#page=8). The latter returned HTTP 404 on direct retrieval, so its area is used only as a secondary sensitivity.

## Why the four contacts fail

[Earlier routing](../new_hope_outlet_20261230/README.md) found four exterior ditch endpoints inside unnamed water polygons intersected by possible receiving streams. [Recompute the contact set](spacing.py) from the frozen USGS records. Extract the 630 by 408 pixel drainage plate on page 102 of the county PDF, then check the dark station marks at the ends of the leader lines. The 6,000-foot bar is about 74 pixels wide. No absolute coordinates were recovered.

Every pairing of four marks and four endpoints must preserve six distances. We compared WGS84 geodesic distances with plate distances under all 24 assignments, irrespective of map rotation or shift. At the nominal scale, the closest two stations are about 2,027 m apart. The closest two contacts are only 280 m apart. Every full assignment misses at least one separation by 4.03 km or more.

Even letting each distance have its own scale within 10%, and moving each mark by four pixels in whichever direction most helps that pair, the smallest possible worst discrepancy is at least 3.53 km. Among all 96 ways to map three of the four symbols to three contacts the corresponding minimum is 1.37 km. Even with arbitrary common scale, the intervals of metres per pixel allowed by those separations never overlap for a triple. The two surviving ordered assignments for a pair in the 10% check are opposite orders of a single distance. A single station or pair could still coincide. This test rules out the full and triple interpretations within the stated allowances. It cannot locate a pipe or infer flow direction. See [spacing results](spacing.json).

## How large was the loss?

Divide each volume change by its own duration and area. One millimetre per day is one litre per square metre per day. These are whole-area equivalent depths, which differ from falling water level on the shrinking inundated part. Volumes from paired tile fits describe the same land. Keep them separate.

| Evidence | Duration | Mean discharge or net loss | Equivalent mm/day |
| --- | --- | --- | --- |
| New Hope, majority water label | 32 days | 8.58–8.75 m³/s | 24.63–25.11 |
| New Hope, at least 90% wet label | 32 days | 7.27–7.37 m³/s | 20.87–21.14 |
| Jones, reported emergency pump-out | 159 days | 12.57 m³/s | 22.36 |
| Twitchell, measured drainage | Five overlapping 28-day intervals | 0.37–0.95 m³/s | 2.15–5.56 |

New Hope uses the [fixed corrected estimates](../new_hope_outlet_20261230/results.json) between March 21 and April 22, 1986 over 30.10 km² of active terrain. Diluting the same volumes over the two whole-district areas gives 16.50–20.09 mm/day. That denominator change illustrates why normalized comparisons depend on the area definition. We have no observation of extra storage on excluded ground. The four estimates share imagery and contemporary terrain. Their spread measures sensitivity to label and tile selection.

**Jones Tract.** [DWR Bulletin 132-05, p. 41](https://cawaterlibrary.net/wp-content/uploads/2024/09/Bulletin-132-05.pdf#page=77) estimates 180,000 acre-feet in storage at June 30 closure over 12,000 flooded acres. [CALFED, PDF p. 134](https://www.waterboards.ca.gov/waterrights/water_issues/programs/bay_delta/wq_control_plans/2006wqcp/exhibits/append2/swrcb/swrcb-16.pdf#page=134) puts storage at about 160,000 acre-feet when pumping began July 12, with operations ending December 18. [Reclamation and DWR, p. 1-24](https://www.usbr.gov/mp/nepa/includes/documentShow.php?Doc_ID=2435#page=46) describe pumping out roughly 140,000 acre-feet by mid-December, the volume used here. These are different quantities and dates. Subtracting them would not yield a measured seepage loss.

The combined estimate is about 444 cubic feet per second, or 441–447 when varying elapsed time by a day. DWR's initial 150,000 and expanded 350,000 US gallons per minute correspond to 334 and 780 cubic feet per second. Full capacity was reached on July 30. The later sustained 300 and early maximum 780 used in the [previous tests](../new_hope_outlet_20261230/README.md) would yield just 94,612 or as much as 245,990 acre-feet over 159 days if maintained. Neither is the event average. No daily time series is reconstructed.

**Twitchell Island.** [USGS OFR 97-350, PDF pp. 7, 10 and 11](https://pubs.usgs.gov/of/1997/0350/report.pdf#page=10) documents direct flowmeter readings. We use the differences ending on March 8 through April 26, 1995 and verify that the two pumps sum to each weekly total. All eight intervals are seven days with both meters present. The five rolling four-week comparisons overlap. The report's under-2% meter error motivates a ±2% sensitivity of 2.11–5.67 mm/day across windows. Manual timing, any missed flows and area uncertainty are separate. The monthly March and April summaries from the same equipment give 3.70 mm/day over 61 days or 3.58–3.82 allowing each end a day. The [district's current 3,636 acres](https://www.rd1601.com/About-Us) provide an area scale. Its current equipment may differ from the two metered pumps in the report.

The [rate calculations](rates.py) and [results](rates.json) keep storage change, pumped volume and farm drainage separate. A net storage decline combines gravity exchange, infiltration, evaporation, pumping and incoming water. Using that decline as a pump withdrawal on top of any explicit losses would double-count them. The comparison provides no historical New Hope pump calibration.

## Where could we measure hydraulic head?

The [USGS site inventory](https://api.waterdata.usgs.gov/ogcapi/v0/collections/monitoring-locations/items?bbox=-121.505%2C38.19%2C-121.39%2C38.27&f=json&limit=3000) returned 77 locations in the prior study box, including 18 stream sites. The [time-series inventory](https://api.waterdata.usgs.gov/ogcapi/v0/collections/time-series-metadata/items?bbox=-121.505%2C38.19%2C-121.39%2C38.27&f=json&limit=3000) returned 11 records, all at [New Hope Bridge](https://waterdata.usgs.gov/nwis/uv/?referred_module=sw&site_no=11336680). Stage and discharge start in 2011. [CDEC SMR](https://cdec.water.ca.gov/dynamicapp/staMeta?station_id=SMR) lists stage beginning December 20, 2010. Neither catalogue supplies 1986 receiving water levels. These feeds could overlap. Other archives may exist.

[Hourly BEN](https://cdec.water.ca.gov/dynamicapp/req/CSVDataServlet?Stations=BEN&SensorNums=1&dur_code=H&Start=1986-02-10&End=1986-05-31) is 2.44 km from the documented levee incident. The [station-specific conversion](../new_hope_events_20261230/README.md) subtracts 0.75 feet then multiplies by 0.3048. The gauge provides 678 of 768 unflagged hours from March 21 through April 21 on its source clock. Its lowest reported sample is 0.978 m. On April 22, with all 24 hours available, the minimum is 0.960 m. Even this is 0.76–0.91 m above the equivalent final surface. The receiver would need to be lower than BEN by at least that much for positive gravity head at that fixed final level during one of these samples. Moving the window one day either way or shifting the inferred surface by ±0.30 m never gives a lower hourly BEN sample than the final surface.

That difference cannot establish conditions at a pump or breach. BEN is remote, hourly readings can miss tidal minima, 90 hours are missing in the primary window, and the inferred levels can be biased by ground changes or residual pools. No hourly level curve was fitted or boundary condition selected. See the [stage check](boundary.py) and [coverage record](stage.json).

## Replaying the checks

Use ordinary Python with assertions and the same geospatial environment and three original private caches described by the [outlet study](../new_hope_outlet_20261230/README.md). Use the matching event download folder with H.source, cdec.source and cnrfc.source. Keep all downloads outside the checkout. The first two Python calls fetch public sources only. Skip both when using the original cached documents. Run the final call offline.

```bash
D=tools/validation/new_hope_history_20261230
mkdir -p "$HISTORY"
python "$D/fetch.py" "$HISTORY"
python "$D/metadata.py" "$HISTORY"
python "$D/verify.py" "$EVENT" "$PARTITION" "$OUTLET" "$HISTORY"
```

[Verification](verified.json) checks byte-for-byte results, a positive geometry control with reversed point order, USGS return totals, unit conversions, missing-hour accounting and vertical sensitivity. [Source links](sources.json), page references, digests and the station queries are preserved. Live catalogues and HTML can change. A changed hash requires inspection and a new receipt. No private measurement archive is published.

The most useful next evidence would be an as-built station and culvert survey with a vertical reference, matching inside and outside level records, and dated deployment and metered discharge records covering the 1986 recession. Any new test should close the budget just once, then verify a separate event.
