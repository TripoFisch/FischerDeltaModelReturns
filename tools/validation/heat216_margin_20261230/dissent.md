# Can independent weather responses flag unreliable local changes?

Registered 2026-12-30T15:24:12.625007+00:00.

Can an ensemble protect local thermal signals while admitting a common change only when local forecasts disagree?

Two calculations using the same water movements can differ when they use distinct atmospheric and initialization assumptions. Changes shared by those calculations give less reason to borrow a different change from other sites.

Retain the support rules and delayed change trajectory of the [earlier weather-sharing method](coherent.md). Use pair, the corrected channel base and the separate original weather simulation L. For each forecast quarter calculate the 25-hour-equivalent slow change of each relative to its own initial slow value. Keep local fast components. Let D be root mean square of (base minus pair) and (L minus pair) in slow changes. Let E be the absolute change difference between pair and the median prediction at other available sites. The primary shrinks the original one-half peer change by D squared over D squared plus E squared. Set the factor to zero at zero denominator. The method is a forecast disagreement diagnostic and does not estimate statistically independent forecast errors.

Compare the full-strength shrinkage, the sign opposition rule and the opposite explanation. For sign opposition, retain the original half adjustment only when at least one of base and L has a signed slow change opposite to pair. For the opposite explanation, use only agreement by applying the complementary factor to the half adjustment. All methods retain the initial one-day delay and the later one-day exchange. Include the initial half adjustment as control and use the shared date, lead, station, change and uncertainty checks for every arm. No calibration on verified arrivals.

See [shared controls and decision criteria](design.md).
