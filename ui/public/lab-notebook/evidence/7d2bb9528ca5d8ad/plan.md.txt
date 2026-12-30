# Can a scheduled gauge update recognize a temporarily empty response?

Does a narrow read of local boundary ticks permit safe recovery without moving the request start or spending more than the existing retry cap?

Use the unmodified hourly fetch planner and in-memory synthetic gauges. Compare regular pages, empty successes followed by later observations, outages and repeated requests. Include established single-site and grouped requests, with hourly, quarter-hourly and daily series.

Compare the existing reader with a private subclass checking only the two preceding reporting ticks in the local store after an empty success. Require a consecutive aligned pair and a due next sample. Keep the HTTP URL and write interval unchanged. Supply at most one earlier local tick as spike context.

Also test waiting a full additional reporting period to avoid probes just after a scheduled reading. Exercise the shared cooldown with simultaneous outages.

Report calls, recovered values, unsupported spikes, repeated failures, old qualifiers and receipt times. Keep ordinary freshness, ordinary revisions, batch membership and original query dates. Require no retry on a complete feed or stale, misaligned or unconfirmed context. Limit additional requests to the existing process budget.

Do not change defaults on synthetic support alone if competition for the shared reservation can suppress existing recovery. Document any counterexample and the next check.

Invented June 2026 gauge records and simulated polling clocks only. No private, field or held-out data. No service or forecast skill inference.
