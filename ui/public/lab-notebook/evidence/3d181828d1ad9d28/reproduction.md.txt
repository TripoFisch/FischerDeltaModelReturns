# Following the upstream perturbation through the network

The goal is to assess whether the fork errors can be explained by an upstream supply problem. A station-level adjustment cannot show what water enters a marsh, which way an adjacent slough will flow or whether the tidal phase changes. The full operated network must be solved again.

## Reproduction

Use the immutable historical controls and private archives in the [Freeport input study](../freeport_forcing_20261231/reproduction.md), [gate sensitivity study](../cross_channel_risk_20261231/reproduction.md), [projection controls](../steamboat_projection_20261231/reproduction.md) and [earlier balance](../fork_balance_20261231/reproduction.md). Keep that Python environment and include the sibling validation directories on the import path.

1. Use `route_replay.py ARCHIVE_BASE RISK_RAW FORCING_RAW ROUTES DAY:original` for each of 08-19, 09-03, 10-03, 10-18, 11-02 and 11-19. RISK_RAW must contain the gate study's original controls. FORCING_RAW must contain the original Freeport check with the unweighted native settings. ROUTES is a new private folder. Verify all six controls before proceeding.
2. Repeat all six with `DAY:hold`, `DAY:average` and `DAY:repeat`. Use the same private output folder. Retain the first prediction and numerical receipt for each case. Never overwrite a completed run.
3. Run `route_grade.py PRIVATE LAB216 PROJECTIONS FORCING_RAW ROUTES OUTPUT`. Copy only aggregate tables and checking receipts to the experiment directory. Check them with `route_verify.py`. The original trajectories, raw series and application times stay private.

## Controls

Use the original five-minute settings through issue, exactly 300 for the preceding 25 hours. Each substitute depends only on that prefix. As a test, mask every later source setting and require identical substitutions. All other prescribed external rates, stages, control settings and conditions through launch stay unchanged. Rules that react to internal levels are left in place. Check identical Delta Cross Channel commands for the full period. Intercept the previously tested verification harness in memory. Its solver and network are unchanged.

Node 330 receives the Sacramento input at the new time on each solver step. Replace that input in the node water calculation and the corresponding source record used for transport. Leave the other inflows to the node in place. Check the resulting signed control volumes including the dead-end inlet from 700, every active channel to Freeport and the two adjoining downstream cuts. Keep the original failed fractional bound for the numerically zero upstream tip and show the independent absolute residual. No source or gate file is edited.

## Interpretation

An RMS error is measured against actual gauge data. The baseline and DSM2 use the same historical input archive. A source substitution changes only Sturgeon's inputs, so it cannot establish a direct victory against a competitor. The two earlier and four later development starts use repeated observations to test sensitivity. They are not independent prospective samples. A source value recorded through issue in an earlier reconstructed case might have used information obtained later, including through centered smoothing.

The response table compares flow error at Freeport in cubic metres per second. Original is the archived midpoint result. Proxy is the earlier immediate-response screen using the previous time-weighted history. Instant substitutes the actual new transport source difference at the old station with no delay. Routed recomputes the whole solution. The two location columns use the calibration point. Supply RMS measures the change in upstream input, response RMS measures the change at the station, and mismatch RMS measures the difference between routed and immediate predictions. The latter three measure sensitivity, not accuracy.

The pooled table retains the two sloughs' seven position options and the same fixed positions at all other stations. For those fixed ones the USBR row is the shared storage label in this table. The original stage comparison subtracts a single mean error in metres for each model, station and full launch. Both weekly scores use that same offset, so a change in week two can affect week one's centered score. See the [two centering tests](../freeport_transition_20261231/centering.md). Strong sign errors keep the original velocity flags at the sloughs and a 5 m³/s flow magnitude check elsewhere. The omission tests remove one later start, never a poorly performing station. A failure on one of the required checks is enough to stop promotion.
