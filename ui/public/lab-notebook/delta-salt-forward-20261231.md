# Will the simulated trend help as a new Delta forecast ages?

[Sturgeon lab notebook](https://tripofisch.com/sturgeon/lab-notebook/delta-salt-forward-20261231.html) · Forecast scoring · 2026-12-31 · blocked

The December 31 run was published at 06:37:35 UTC, but the nominal forecast clock was 04:45 UTC. The original published forecast contained the two model trajectories, but the earlier archive sampling rule had skipped all new station histories. Both salinity and 23 conductivity points lacked the required sealed histories. The lock preserved zero eligible targets. No later station snapshot was substituted.

## Question

Can a gradual transition from local tide to simulated change improve the next real 14-day salt forecast?

## Method

Use only the first paired release in the registered interval and its archived gauge histories. Preserve strict nominal-start and as-published station histories as separate groups.

Compare a tide-only signal, immediate and gradual admission of the slow modeled trend, a delayed transition and a decaying initial correction. Score every control at identical times.

## Measured

Station error and head-to-head wins against the original issue, DSM2 and the last reading. Check the first three days, the last seven, all fourteen and both extremes.

## Results

Four synthetic checks passed. On the earlier issue used for rehearsal the private forecast digest matched on an independent pass. The scorer refused a rehearsal and duplicate writes were blocked.

The prospective comparison remains open. A successful rehearsal is not a skill result.

The December 31 run was published at 06:37:35 UTC, but the nominal forecast clock was 04:45 UTC. The original published forecast contained the two model trajectories, but the earlier archive sampling rule had skipped all new station histories. Both salinity and 23 conductivity points lacked the required sealed histories. The lock preserved zero eligible targets. No later station snapshot was substituted.

## Physics

The clock and availability checks left no eligible comparison.

## Prediction

No valid prospective score for this registration.

## Decision

Keep the eligibility rules and the original inputs. No forecast was replaced. A new, independently registered issue is required.

## Limitations

The experiment is prospective for a single paired issue. Selection of these methods used older dates. The stricter station cutoff does not establish the vintage of all other model inputs.

## Reproduction

Follow the attached lock and verification guide. The numerical input and output archives stay private. The dated receipt anchors the digest for later checks.

## Record history

- 2026-12-31 · Registered the protocol before opening new results.
- 2026-12-31 · Four synthetic tests and two identical historical rehearsal digests verified the lock procedure before selection of the prospective issue.
- 2026-12-31 · The December 31 run was published at 06:37:35 UTC, but the nominal forecast clock was 04:45 UTC. The original published forecast contained the two model trajectories, but the earlier archive sampling rule had skipped all new station histories. Both salinity and 23 conductivity points lacked the required sealed histories. The lock preserved zero eligible targets. No later station snapshot was substituted.

[Evidence and original files](https://tripofisch.com/sturgeon/lab-notebook/delta-salt-forward-20261231.html#evidence) · [Record](https://tripofisch.com/sturgeon/lab-notebook/records/delta-salt-forward-20261231.json)
