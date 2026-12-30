# Twitchell Island drainage and timing

**Keeping the last measured rate gave the smallest overall error on the next interval.** Averaging several readings obscured winter changes, and even a generous allowance for rain moving through storage failed to beat that simple comparison. A constant rate can reproduce a monthly volume exactly while delivering water at the wrong time.

This study concerns ordinary agricultural drainage on a reclaimed island. The [earlier historical study](../new_hope_history_20261230/README.md) used a handful of these same readings to place the 1986 New Hope flood recession in context. Twitchell supplies a distinct site and operating regime. These historical meter observations do not identify pumps, levels or flood procedures at New Hope. No model, issued score, pump schedule or channel connection changed.

## Which observations are usable?

[USGS Open-File Report 97-350, PDF pp. 7 and 10–11](https://pubs.usgs.gov/of/1997/0350/report.pdf#page=10) describes direct dial readings from two in-line flowmeters. California DWR read them approximately weekly and USGS approximately monthly. We used the weekly differences, in acre-feet, with one international foot equal to 0.3048 m and 43,560 ft² per acre. At each interval, mean discharge is the measured volume divided by elapsed seconds using calendar days. The table gives no time of day or exact operating hours.

The [meter audit](meters.json) checks all 73 listed dates. Five readings were missed. Each subsequent cumulative difference covers both weeks. A reported zero remains a measured zero. The first volume has no measured start and the last extracted date runs backward to January 1995 after December 1995, despite the heading referring to January 1996. The scan decoder was unavailable to resolve the text-layer conflict. Both endpoint volumes stay in the total audit and outside timing comparisons.

Every east and west pair adds to its printed total within rounding. The printed and recomputed weekly sums both give 14,652.16 acre-feet. The report compares this to the rounded monthly total of 14,652 through December 1995. These are readings of the same equipment with different cutoffs. Adding the monthly January 1996 figure gives 15,985 acre-feet, a different time span.

That leaves **66 timed differences covering 496 days**, August 9, 1994 through December 18, 1995. Together they account for 13,523.92 acre-feet and an average 0.389 m³/s. The west meter recorded volume in all 66 intervals and the east in 47. Dropping the east would lose 3.27 million m³, 19.6% overall. Its share reached 69.0% in one interval, and averaged 27.6% by volume in November–March versus 9.2% in April–October. The two meters need separate accounting. This timing cannot distinguish simultaneous operation from alternating use.

Two searches for finer timing were inconclusive.

- [USGS continuous monitoring](https://www.usgs.gov/centers/california-water-science-center/science/high-frequency-monitoring-delta-island-drainage) includes Twitchell and two Staten Island pump sites. The [three station inventories](inventory.json) returned 24 water-quality records. None measures pump discharge or water level. The site descriptions also indicate changing land use since the meter study.
- [Richardson and colleagues](https://doi.org/10.1029/2020JG005883) report a daily meter cross-check on Twitchell but derive discharge using electricity and pump efficiency. Their [public HydroShare collection](https://www.hydroshare.org/resource/c9a7e238c1484b439dba619aa3169bed/) returned HTTP 404 on the initial file-list request. Its resource map and workbook were retrievable. The [one worksheet](workbook.json) has sample identifiers, chemistry, dates and an outflow column in acre-feet, with no separately identified daily meter series. We excluded this estimated flow.

## How much does averaging hide?

For each consecutive four-interval block, give a hypothetical store a uniform supply equal to that block's total drainage divided by its length. At each dial reading accumulate the supplied volume minus the metered volume. The difference between the highest and lowest cumulative values is the smallest capacity that can cover those sampled imbalances, with the starting inventory allowed to vary. For the calculation see [balance.py](balance.py) and the [registered controls](meters.md).

The uniform supply uses the block's eventual measured total. This is a water-accounting calculation with hindsight. Real inflows from irrigation, seepage, rain and upstream storage are unknown. Different input histories and different starting inventories change the result. Unsampled operations within each week can increase the necessary capacity. Do not read the computed numbers as measured ditch or floodplain storage.

- The first alignment gave 16 complete blocks. The median imbalance range was **30,140 m³**. The largest was **305,262 m³** between December 7, 1994 and January 11, 1995, a 35-day block containing a missed reading. The cumulative discrepancy peaked on day 14. Independent ±2% perturbations to each interval's volume gave 288,594–321,930 m³ at the 16 corner combinations. The source's instrument specification motivates this sensitivity. The scenarios carry no probability assignments.
- Independent buffers for each pump would require a larger combined volume in 12 of 16 blocks, by up to 119,487 m³. Pooling lets opposite timing errors cancel. This calculation does not establish direct hydraulic access to the same storage.
- Starting one, two or three readings later changed block maxima to 368,176, 344,524 and 237,480 m³. Keeping only 5–9-day spans and restarting at every gap yielded a first-alignment maximum of 152,535 m³, yet another alignment still reached 368,176 m³. Consequently a single maximum cannot specify a physical capacity.
- Mean absolute flow discrepancy was 0.0602 m³/s on the first alignment despite exact final volume closure. No issuing system could know those block totals in advance.

## Can older readings predict the next rate?

Compare each method on the same 62 successive targets covering 461 days, after four readings of history. Mean absolute error weights each interval by elapsed time. The four-interval means also weight by duration. A second comparison restarts after each 14-day interval, leaving 51 targets over 356 days. See [all results](results.json) and the [initial plan](plan.md).

| Information from preceding intervals | All | November–March | April–October | Regular spans |
| --- | ---: | ---: | ---: | ---: |
| Last rate | 0.0849 | 0.1175 | 0.0576 | 0.0808 |
| Fourth previous rate | 0.2100 | 0.2847 | 0.1475 | 0.1919 |
| Four-interval average | 0.1435 | 0.1952 | 0.1002 | 0.1311 |
| Average east, hold west | 0.1176 | 0.1682 | 0.0753 | 0.1054 |
| Hold east, average west | 0.1152 | 0.1405 | 0.0940 | 0.1108 |

All numbers in this table are m³/s. Using the last rate underestimated the total across those targets by 268,631 m³. Repeating the fourth interval had smaller net bias but much larger timing errors. Averaging the east component helped in the partial 1994 sample, 0.0396 versus 0.0428 m³/s, then hurt in 1995, 0.1389 versus 0.0963. The years span different seasons. The overall ordering against the last reading survived all four fixed ±2% component-calibration scenarios.

These are past-reading replays. Actual reporting delays are unknown. Duration-weighted scoring uses the observed interval lengths after the fact. The meter data cannot grade hourly operation, tidal timing, or performance of an issued forecast.

## Does rain explain the jumps?

We registered [a rainfall control](rain.md) after the initial meter tests, [flag exclusions](rain-quality.md) before the rain comparison, and [a finite storage test](routing.md) after the direct response failed.

[NOAA daily summaries](https://www.ncei.noaa.gov/support/access-data-service-api-user-documentation) and the [GHCN-D station inventory](https://www.ncei.noaa.gov/pub/data/ghcn/daily/ghcnd-inventory.txt) supplied the [three nearest qualifying station requests](rain-sources.json) based on the nominal pump position in the USGS site identifier. The Antioch precipitation station, 15.4 km away, had 497 usable days of 499. USW00023202 returned only its header. Stockton Fire Station 4 had 101 usable days and 365 days explicitly [marked presumed zero](https://www.ncei.noaa.gov/pub/data/ghcn/daily/readme.txt). Those 365 were excluded. Neither other site supplied a complete eligible pair of rain intervals. The [unit check](units.json) compared metric precipitation with native tenths of millimetres on all 598 usable station-days, with zero discrepancy after conversion.

For a diagnostic rainfall equivalent multiply measured depth by the [current district area of 3,636 acres](https://www.rd1601.com/About-Us), then divide by time. The remote rain gauge and current district area are imperfect proxies. Test half and all of this equivalent as changes to the last measured rate, with negative rates clipped at zero. These are deliberately simple sensitivity limits. We estimated no runoff coefficient.

1. In [the direct test](rain.json), add the rainfall-equivalent change between the last two meter intervals. On 60 matched targets, error rose from 0.0793 to 0.1452 m³/s at half response and 0.2163 at full response. Using the actual target rainfall in hindsight also lost on its own support. Shifting the rain calendar by a day did not rescue either comparison.
2. In [the routing test](routing.json), distribute each daily pulse evenly across seven days or apply that operation twice for a triangular 13-day release. The durations reflect meter cadence. Neither is a surveyed travel time. Require 12 days of prior rain history. Compare the change in release from the previous interval to the next nominal seven days without new rain. On 59 targets the half-response seven-day case reduced error from 0.1394 for immediate delivery under the same dry assumption to 0.1055 m³/s. The triangular response gave 0.1123. Both lost to 0.0803 from the last reading.
3. Using target rain and actual interval length in hindsight still gave 0.1007 versus 0.0814 m³/s on 58 targets. A small subset of 13 regular winter targets improved, 0.1062 versus 0.1208. The matched regular warm subset worsened, 0.0640 versus 0.0573. No rule improved overall. Target isolation tests perturb future rain and verify that past-only predictions stay unchanged.

This evidence favors preserving each measured contribution and retaining the last interval as the next benchmark. Before using a physical controller, obtain pump start and stop times, in-ditch water levels, and matched discharge including any parallel outlets. A second island with those measurements would test transfer. An emergency flood would require its own observed controls.

## Reproduce

Use Python with assertions enabled and pypdf. HISTORY is the external [previous study cache](../new_hope_history_20261230/README.md) with usgs.pdf and twitchell.html. PUMP is a separate private folder outside the checkout. The first four Python commands request only public data. Skip them when the matching cache is available. Run the final command offline.

```bash
D=tools/validation/delta_island_pump_20261230
mkdir -p "$PUMP"
python "$D/inventory.py" "$PUMP" fetch
python "$D/workbook.py" "$PUMP" fetch
python "$D/rain_source.py" "$PUMP" fetch
python "$D/units.py" "$PUMP" fetch
python "$D/verify.py" "$HISTORY" "$PUMP"
```

[Offline verification](verified.json) compares immutable numeric outputs and checks meter arithmetic, missing data, calendar support, uniform and opposite pump timing, pulse conservation, data isolation, precipitation units and a separate volume calculation of persistence error. Online metadata and inventories can change. If a digest differs, examine the source and document a new snapshot before comparing results. No raw observations or workbook are distributed.
