# Can a Tacoma thermometer carry a forecast two weeks?

Registered on December 27 UTC at `e769a47a8c9d7c9760d98f2b88f7ff90ee4ef1dd`.
Only 9446484 Tacoma qualified in the [six-site screen](protocol.md).
That screen revealed coverage and sensor depth. Prior [Columbia
calculations](../columbia_thermal_20261227/README.md) used the same
dates at a different station. Test the original fixed [memory
calculation](../columbia_thermal_20261227/memory.md) without
fitting it to the marine site. There is no operational Sturgeon
temperature forecast to score here.

## Freeze inputs and windows

Take all ten 2026 starts at 03 UTC on August 1, 4, 7, 10, 13, 16
and December 1, 4, 7 and 10. Require unique unflagged hours at
Tacoma only, through August 31 or December 25. Keep 336 hourly
targets per start. Fit the local calendar from July 25 through
August 31 and November 24 through December 25 of 2016–25. Keep
all ten prior years, require at least six for each clock hour
used and give each year equal weight for the same UTC month,
day and hour. No use of outcomes to construct the forecast.

At two and six hours of reporting delay, retain at least 58 of
the preceding 72 hours ending at cutoff with a last reading no
more than two hours older than cutoff. Separately compare holding
that reading, using the calendar alone and adding the mean
observed departure from that calendar to each forecast, decaying
exponentially with 14-day time constant from the last reading.
Do not backfill. The archive lacks original observation versions.
Report this as a retrospective time-cutoff test only. No claims
about what was published locally or the actual receipt time.

## Decision

Use all eligible observations. For coverage require three starts
per season with 80% of the 24 hours in every day. Report failed
starts, numbers of matched and distinct hours, RMSE, signed mean
and middle 80% errors and range of start errors. Report each day,
days 2–3, 1–3, 4–7 and 8–14. Require 5% lower error than both
controls on days 1–3 and 8–14 and no more than 5% deterioration
on day one, days 2–3 or days 4–7. Require a smaller week-two
middle 80% width than holding. Require success in both seasons
and delays for a prospective trial. No agency scores, protected
habitat claims or operational changes from this test.
