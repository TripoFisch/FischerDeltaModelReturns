# A one-hour test at Emmaton

**Keep the archived labels.** Treating Pacific Standard Time stamps as civil time makes the summer model errors look smaller, but the daily upper records then stop agreeing. Both November starts still miss the tide by over two hours.

## Which clock is under test?

The [station definition](../../../regions/sf-bay-delta/dsm2.toml#L499) selects CDEC event conductivity at EMM. The [JSON adapter](../../../python/fdmr_adapters/cdec.py#L87) reads the date field and adds eight hours to get UTC throughout the year. Sensor 100 supplies upper or default conductance. A separate Montezuma study raised a timing question for CSV stage. That is a different route, instrument and quantity.

The [registration](decker-timestamp-plan.md) followed inspection of the [day-boundary analysis](clocks.json). The second calculation interprets the same recorded local labels as Pacific civil time. It changes the implied summer UTC by −60 minutes, with no change on either November replay. No source changed. The six periods contain no ambiguous clock-change hour. This exercise does not test how duplicated wall times get stored on a fallback day.

## What do the daily reports say?

Using the original labels, five of six September and October averages agree with the Reclamation upper report to half a µS/cm when calculated from the 96 readings **after** midnight through the following midnight at 07 UTC. Zero of six agree for the midnight-inclusive start convention, or for either fixed-standard boundary at 08 UTC. Under the alternative summer interpretation no day agrees by this criterion for any of the four combinations. The [daily summaries](timestamp.json) show all minima and maxima too. The half-unit threshold tests integer rounding, not instrument accuracy.

Shared source data, report conventions and endpoint rounding are unresolved. Neither the local labels nor the daily report alone supplies a traceable independent UTC reference. A check against the same instrument's raw timestamp in UTC would be more decisive.

## How much do the scores move?

Each row uses the intersection of *valid readings* available under both label assumptions, paired with the same forecast targets. Clock sensitivity therefore omits four summer endpoints and observations absent from either grid. Negative hours indicate early peaks. Errors are root mean square differences in µS/cm. The archived QUAL endpoint is a different location in the model, so these columns illustrate timing sensitivity only.

| Start | Pairs | Peak delay, original h | Civil h | Sturgeon original | Civil | QUAL endpoint original | Civil |
| --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| 19 Aug | 1340 | -1.13 | -0.14 | 339.2 | 335.0 | N/A | N/A |
| 3 Sep | 1340 | -0.84 | 0.13 | 716.9 | 697.0 | N/A | N/A |
| 3 Oct | 1340 | -1.42 | -0.43 | 1087.5 | 969.1 | 1196.0 | 1078.1 |
| 18 Oct | 1339 | -1.80 | -0.80 | 1006.0 | 801.3 | 1098.5 | 897.0 |
| 2 Nov | 1344 | -2.13 | -2.13 | 1199.8 | 1199.8 | 1299.3 | 1299.3 |
| 19 Nov | 1189 | -2.51 | -2.51 | 821.6 | 821.6 | N/A | N/A |

The test changes only the verification times. Holding the last reading and restarting with different inputs would require new issue-time checks. This comparison neither changes those earlier scores nor demonstrates a better transport model. [Audit code](clock_audit.py) · [All seven intervals](timestamp.json) · [Field evidence](field.md).
