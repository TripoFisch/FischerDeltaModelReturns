# Why can the gate and its equation disagree while the water budget closes?

Can solver precision account for the apparent gate trade-off at Roompot, and are the largest discharge mismatches associated with nearly equal levels?

## Design

The prior paired run found a maximum instantaneous difference of about 47 m³/s between Sturgeon's solved discharge and direct reevaluation of the device law. Mass storage and the closed gate checks passed. Before any additional solves, retain the original controls and test the widest discrepancies with current, geometry, area, unit and gaps_mean. Use the continuous ordinary period and Pia with measured exterior support, step 300 seconds. Keep 150 seconds as an existing separate time-step test.

Repeat the native solver with stopping tolerances of 10⁻⁴, 10⁻⁶ and 10⁻⁸ via a local test wrapper only. Retain failure records. Check the exterior-minus-interior head, flow including direction, reevaluated instantaneous native device law, exchange at the adjacent channel, and changes to model stages and closures. Tabulate residuals below an absolute 0.1 mm head and above it. Only use 10-minute exact target pairs.

## Evidence and decision

Require agreement within 0.001 m in each gauge's RMSE and equal closure instants at a fixed step. Require unchanged within-window error ordering of candidates at 10⁻⁶ and unchanged candidate pass or fail decisions. Report evidence if slack-flow residuals remain despite smaller errors elsewhere. Do not infer mass loss from a law mismatch or calibrate the stopping tolerance to the field.

## Calendar and protection

Work only on the four named RWS gauges from the existing Zeeland checks. Use Storm Pia from 20 December 2023 00 UTC, score 21 December through 23 December 12 UTC. Use the ordinary comparison from 22 November 2026 00 UTC, score 24 November through 8 December 00 UTC. Include up to one day before the ordinary start and one hour after the end for boundary support only as in the earlier replay. No 2025, C97 or other holdout data. Preserve historical controls, raw data and operational code. Run calculations on the designated local guest only. Both windows were studied before. These are hydrodynamic replays with measured exterior stage, never issue-time forecasts.

## Limits

Near equal heads the free-surface discharge relation has a large derivative. A small level residual can correspond to an appreciable instantaneous flow difference. Two short replays cannot settle accuracy for every channel.
