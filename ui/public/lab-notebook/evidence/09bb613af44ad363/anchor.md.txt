# Recent background water temperature under a repeating cycle

Follow the [incoming-water check](imports.md) exactly for flow, stations, clocks, observations and weighting. Only the seven approved development periods. No downstream forecast or operational change. The earlier test showed that holding the most recent reading often beat using the existing fitted oscillation around the longer mean. Test whether the source water level of temperature can shift independently of the oscillation.

Use the same seven-day, pre-issue-only least squares fit with a nuisance intercept and linear trend, a 24-hour pair of harmonics and, in two cases, a 745-minute pair. Keep only the oscillatory terms. Use the same support, rank and conditioning rules as before. Reject estimates outside −2 to 45°C or with the newest measurement older than four hours. Keep the prior constant on unsupported cases. Forecast each quarter hour through the same cutoff. No post-issue readings as predictors.

1. Primary. Subtract the fitted daily and tidal oscillation at the last observed time from the last reading. Add the forecast oscillation to that fixed temperature level.
2. Make the level robust to a single reading by taking the median of observation minus oscillation in the preceding six hours, requiring three distinct hours of readings.
3. Use that same six-hour median, retaining only the daily oscillation.

Require mean errors lower than holding the latest reading and the existing constant, five or more starts beating both, no station over 5% worse than either, plus positive gains over both if any date is omitted. Report both weeks independently. As a sensitivity check omit source-starts with less than 75% of measured hourly counts (one measurement per hour expected, regardless of the original sampling interval). This check precedes the positive inflow filter, which can remove ebb tide readings. Show coverage and station losses even if the aggregate improves. Any pass would justify testing the candidate in the solver only.
