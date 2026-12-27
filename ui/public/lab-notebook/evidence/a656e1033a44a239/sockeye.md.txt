# Can the Ballard sockeye chart supply a real daily passage series?

Registered on December 27 UTC at `e769a47a8c9d7c9760d98f2b88f7ff90ee4ef1dd`. The [agency search](protocol.md)
did not establish multi-year daily Chinook histories. It did identify
a [Washington state chart](https://wdfw.wa.gov/fishing/reports/counts/lake-washington)
served separately for **sockeye**. The public schema has 16 historical
year fields. Check them against independent labels and the agency's
annual table. This is a different species, never a replacement for
Chinook. We have seen schema and availability only. The web search
surfaced isolated contemporary and historic sample records, including
weekly numbers and aggregate totals. Do not read or use the current
2026 daily series.

## Record and method

Check the saved [chart](https://pssp-count.wdfw-fish.us/salmon_counts_ballard.json)
from the preceding experiment. Ignore all fields except month and day
from the display date and named historical offsets back from 2026.
Verify the agency's display mapping, count units and year convention
through original table labels and the published annual totals for
2010–25. Use historical date-specific entries only. Exclude averages
and current counts. Establish whether the values are daily counts
or cumulative. Require unique dates and finite nonnegative integer
values. Do not turn blank or absent days into zero. Verify coverage
and total differences by year, including any late observations
outside the usual dates. Do not infer individual catches, absolute
abundance or total surviving adults at spawning grounds.

Use daily counts as published, preserving zeros only where explicitly
listed. If values are cumulative, require monotone totals for every
included year and two adjacent recorded dates for differences.
Check total agreement to within the larger of ten fish or 1% of the
published annual total. Exclude years failing that rule. Do not rescale
a season, fill gaps or change year mapping to improve agreement.
Check differences from other reporting methods. Disclose uncertainty
about effort, expansion, passage routes, revisions and availability.

## Next step

The common window is June 15 through July 28. For an independent
14-day study require complete support throughout these dates in at
least six years from 2010–19 and four in 2020–25. Report all gaps and
document counts that remain uncertain. Stop this study at coverage.
A separate plan will be required to test predictions, with no current
season information and no comparison against a model of total returns.
If daily timing cannot be verified, report what *is* supported and
do not fit a daily forecast.
