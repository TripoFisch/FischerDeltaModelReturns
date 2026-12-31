# Does the wetland improvement survive full nonlinear river routing?

[Sturgeon lab notebook](https://tripofisch.com/sturgeon/lab-notebook/prospect-solver-20261231.html) · Whole-system quality assessment · 2026-12-31 · completed

Adding two linked tidal basins cut later Sutter flow error from 48.0 to 27.2 m³/s and Miner from 98.7 to 26.9. The same connections caused major errors at Miner on earlier dates. Shag and several upstream discharges also worsened.

## Question

Can two native wetland storage surfaces improve Sutter and Miner flows in the operated Sturgeon network without passing the loss to other branches?

## Method

Reproduce six open historical controls with the original operating rules, seven-day initial water history and matching DSM2 archive. Split Miner reaches 389 and 390 at their midpoints. First run that change by itself, then add two water surfaces joined by a reversible passage. Check the entire hydraulic network on each original five-minute clock.

Compare a surface whose wetted area follows level, a fixed surface and a broader outlet sensitivity. Keep the same paired quarter-hour station projections for each trial. Require improvement against both native controls at Sutter and Miner, an advantage over matching DSM2, fewer strong direction errors and protection of the named neighbors. These are development cases.

## Measured

Root mean squared discharge error in m³/s, level error in metres after removing each series mean on common clocks, and strong sign disagreements with paired gauge velocity and flow. Individual dates, weeks, counts and losses are retained.

## Results

All 24 new solves converged. The split-only control gave 48.029 m³/s at Sutter and 98.675 at Miner over the four later periods. The largest summed absolute storage residual divided by outer exchange was below 6 parts in ten billion. The largest pressure discrepancy was 0.128 mm. No run needed more than five subdivided steps.

On 5,266 Sutter readings the primary trial scored 27.184 m³/s against 48.024 for untreated Sturgeon and 47.981 for DSM2. Strong opposing-current errors fell from 955 to 177 of 5,178. DSM2 missed 956. On 5,244 lower Miner readings the primary scored 26.946 against 98.730 and 98.721 respectively. Both gauges improved over both controls on all four later starts.

Steamboat fell from 41.550 to 41.315 m³/s on 2,667 supported readings. Ryer fell from 567.509 to 498.325 and below Georgiana from 69.880 to 68.888. Freeport also improved. The trial beat matched DSM2 on six of ten later discharge pools and all ten centered levels.

Shag rose from 94.952 to 95.071 m³/s. This alone failed the registered neighbor screen. Other losses covered the Sacramento above the Cross Channel at 73.001 to 79.005, Georgiana at 18.900 to 19.636 and the Cross Channel at 49.610 to 55.559. The Cross Channel had just one supported later period for flow.

Fixed area scored 27.299 and 26.304 m³/s at Sutter and Miner. The broad outlet gave 23.776 and 32.202 respectively and 29 strong Sutter sign misses. Both alternatives also failed Shag. The broad outlet had still larger losses at Georgiana and on the Sacramento above the Cross Channel.

In August and early September the primary degraded Miner from 24.555 to 111.050 m³/s. The two alternatives scored 110.149 and 127.741. An unconditionally active wetland would create a large false signal during those earlier intervals.

## Physics

The later reversal problem is consistent with missing tidal storage downstream. Recomputing river momentum and conveyance improved the response more than the pressure approximation. The dry-period sensitivity shows why historical opening state matters.

## Prediction

Across the four later starts this coupled trial cut Sutter and Miner errors by about 43% and 73% relative to same-file DSM2. Those figures describe paired historical hydraulics. They cannot establish independent operational skill.

## Decision

Reject the always-open midpoint network. Keep the fixed geometry and controls for comparison with a dated, mapped restoration, while protecting the neighboring stations.

## Limitations

Opening positions are midpoints in this trial. Intertidal storage is from the conceptual study. The timing and state of the openings, control structures and vegetation were not observed in this replay. Early periods test the consequences of turning the feature on when it may have been inactive.

All results use the six previously studied development starts only. November 19 retains 332 hours. The original hydraulic archive includes information reconstructed later. These are historical tests, not forecasts made from issue-time inputs alone. Gauge velocities can confirm direction but can share data or faults with the paired discharge.

## Reproduction

Use the prior prospect_reference_20261231 paths and the exact November 19 archive that reproduced each untreated run. Add the study and its dependencies on PYTHONPATH. Run test_native_pools.py first.

Run native_replay.py BASE REFERENCE TRAJECTORIES DATE:METHOD for each approved launch and each of split, tidal, fixed and broad. Then grade_native.py PRIVATE LAB REFERENCE TRAJECTORIES SCORES. The control, station and data fingerprints are in the prior study. Keep the private arrays.

Run verify_native.py against the summaries here and in prospect_reference_20261231 to verify counts, pooled errors and every acceptance decision.

## Record history

- 2026-12-31 · Registered the protocol before opening new results.
- 2026-12-31 · Reject the always-open midpoint network. Keep the fixed geometry and controls for comparison with a dated, mapped restoration, while protecting the neighboring stations.

[Evidence and original files](https://tripofisch.com/sturgeon/lab-notebook/prospect-solver-20261231.html#evidence) · [Record](https://tripofisch.com/sturgeon/lab-notebook/records/prospect-solver-20261231.json)
