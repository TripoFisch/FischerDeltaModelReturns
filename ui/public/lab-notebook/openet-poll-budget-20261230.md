# Can a daily satellite feed stay inside a monthly request budget?

[Sturgeon lab notebook](https://tripofisch.com/sturgeon/lab-notebook/openet-poll-budget-20261230.html) · Watershed observations · 2026-12-30 · completed

A two-day polling interval used 96 requests in a simulated 31-day month. Hourly collection used 4,464. Both reached the same final observation date.

## Question

How often can the existing six sample areas be updated together while preserving missing-data alerts and staying within the public entry-level request limit?

## Method

Count model requests under the 2.1.4 hourly and full cycle plans, without contacting a metered endpoint. Compare with fixed two-day sampling and a quota-aware interval that reserves room for a bounded earlier window following a rejected newest date.

Replay 31 days of hourly cycles, including duplicate runs, an interruption, UTC rollover and a simulated service with unavailable trailing dates. Use six fixed polygons per batch. Persist checks separately from the observations.

## Measured

A configured six-polygon area should stay below 100 planned calls in 31 days for a single shared runner. Count rejected calls, retries and fallbacks. No synthetic current data, false successes, unbounded quota probes or swallowed service failures. Report delay and limits under credentials shared with other applications.

## Results

The public entry tier lists 100 requests per month. Under a scripted four-day delay, hourly calls for six areas required 4,464 requests in 744 hours. Of those, 4,278 requested only dates beyond the available records.

With a stored reservation before each batch and no immediate retries, the same test made 96 requests and had no rejections. Both collectors reached January 25, 2027 inclusive. The hourly control could be one day ahead between batches.

An extra six calls on every alternate slot would exceed 100. Replacing the next scheduled query with the earlier cutoff keeps the same upper bound. Repeated cycles, interruptions and assistance from older dates all use the same reservation.

## Physics

Satellite water loss is a daily estimate available after a delay. Repeated checks for the same daily result do not add observations.

## Prediction

No model forecast will be selected or evaluated. Leave issued forecasts, solver settings and protected dates untouched.

## Decision

Use one batch every two days for this six-sample region and retain HTTP errors in the batch report. The cost is a longer wait when data become available between batches.

## Limitations

The published quota is an external constraint. The active account tier and usage are unknown. Attribution of the observed 404s remains untested without a valid guest credential.

The isolated runner had no configured OpenET credential. No authenticated request was made. The controlled tests assess the collector only and do not establish that live delivery has resumed.

## Reproduction

Follow the attached plan against the private branch based on 1194c3aae756e811de8766539a78a645bff24d0e.

From the project root, run the two scripted replays and tests listed in the evidence notes. Use a separate store and one serialized runner per variant.

## Record history

- 2026-12-30 · Registered this separate scheduling question after reading the provider quota and before calculating comparative request counts.
- 2026-12-30 · Retained the two-day schedule under the single-store assumption. Extra queries on failures would consume the available budget.

[Evidence and original files](https://tripofisch.com/sturgeon/lab-notebook/openet-poll-budget-20261230.html#evidence) · [Record](https://tripofisch.com/sturgeon/lab-notebook/records/openet-poll-budget-20261230.json)
