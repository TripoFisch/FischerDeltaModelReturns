# Can a daily satellite feed stay inside a monthly request budget?

Registered at 2026-12-30T04:13:21.669658+00:00 before evaluating the candidate.

Count model requests under the 2.1.4 hourly and full cycle plans, without contacting a metered endpoint. Compare with fixed two-day sampling and a quota-aware interval that reserves room for a bounded earlier window following a rejected newest date.

Replay 31 days of hourly cycles, including duplicate runs, an interruption, UTC rollover and a simulated service with unavailable trailing dates. Use six fixed polygons per batch. Persist checks separately from the observations.

A configured six-polygon area should stay below 100 planned calls in 31 days for a single shared runner. Count rejected calls, retries and fallbacks. No synthetic current data, false successes, unbounded quota probes or swallowed service failures. Report delay and limits under credentials shared with other applications.

The published quota is an external constraint. The active account tier and usage are unknown. Attribution of the observed 404s remains untested without a valid guest credential.

Preserve all issued data. No effect on held-out forecast dates. Only a simulated protocol test and a dry plan. The 2.1.4 baseline sources are pinned in the [refresh plan](plan.md). [Provider quota](https://openet.gitbook.io/docs/additional-resources/quota). [California daily data latency](https://etdata.org/wp-content/uploads/2025/12/CA-DWR-OpenET-Data-Access-Summary-September-2025.pdf).

Original cycle.py SHA-256 ac553d977f29d55acab0b234da8acc33113875b05ec973a25a6775256210d951
