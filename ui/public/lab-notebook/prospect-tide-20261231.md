# Did the wetland change average flow or the tidal swings?

[Sturgeon lab notebook](https://tripofisch.com/sturgeon/lab-notebook/prospect-tide-20261231.html) · Whole-system quality assessment · 2026-12-31 · completed

Restoring storage helps the tidal swing in Miner. Sutter retains a smaller flow deficit even after the tidal response improves. The November flood also lacks upstream water.

## Question

Which part of Sutter and Miner discharge error changes with restored storage, and what happens to the missing branch flow during false reversals?

## Method

Break each paired error into a mean, a twice-daily oscillation, a daily oscillation and the remaining variation. Compute components on each actual gauge clock, with no gap filling. Verify that squared terms sum to the initial error.

Compare the original model, DSM2, numerical split controls, a pressure trial and both fully coupled wetland geometries. Also check simultaneous 25-hour branch averages on the subset of originally wrong Sutter directions with adequate gauge coverage.

## Measured

Squared error by component, fitted discharge and relative level, model timing, 25-hour mean branch flow and simultaneous errors.

## Results

Across four later periods, the twice-daily component accounts for 63.4% of the original squared discharge error at Miner and 41.3% at Sutter. At Miner that component fell from 78.60 to 17.14 m³/s with mapped storage and to 8.01 with the earlier geometry. At Sutter it fell from 30.85 to 18.06 and 9.32.

The mapped run reduced the mean-error component at Sutter from 17.94 to 15.91 m³/s. Sutter to Miner relative-level error fell from 11.97 to 9.80 cm. At Steamboat, 58% of the mapped squared flow error remained outside those three fitted terms.

At 200 originally wrong Sutter signs with complete running comparisons in the October 3 period, untreated Freeport flow was high by 0.6 m³/s. Sutter and Steamboat combined were low by 15.9 and the main stem above the Cross Channel high by 16.0. The mapped geometry reduced those branch and main-stem gaps to 10.0 and 10.3 m³/s.

In the last period only 27 such running comparisons remained. Freeport was low by 28.6 m³/s and the branches by 34.8 in the untreated test. The mapped variant still lacked about 28.1 at Freeport and 30.2 in the branches even though no strong direction errors remained in this small subset.

## Physics

October points to a split or hydraulic response error. A common upstream deficit also appears in the much smaller final sample. Local storage cannot supply missing river water indefinitely.

## Prediction

These decompositions describe existing paired errors. They do not establish independent predictive performance or isolate all causes.

## Decision

Keep the tidal-storage and mean-flow questions separate. Test branch partition and upstream supply with their own controls before changing any hydraulic parameters.

## Limitations

Short windows mix nearby tidal lines. The sequential fit allocates overlapping variation in a fixed order. It cannot distinguish every tidal constituent or assign causation. Running averages overlap. Channel storage, intervening flows, travel time and measurement differences all enter the station balance. The common-period count can be small.

## Reproduction

Use the archived controls and completed prospect_solver_20261231 and prospect_spur_20261231 outputs. Run test_terms.py then pressure_terms.py PRIVATE LAB SOLVER_SCORES SPUR_SCORES OUT. Include the earlier validation directories on PYTHONPATH. Run verify_terms.py on the public tables.

## Record history

- 2026-12-31 · Registered the protocol before opening new results.
- 2026-12-31 · Keep the tidal-storage and mean-flow questions separate. Test branch partition and upstream supply with their own controls before changing any hydraulic parameters.

[Evidence and original files](https://tripofisch.com/sturgeon/lab-notebook/prospect-tide-20261231.html#evidence) · [Record](https://tripofisch.com/sturgeon/lab-notebook/records/prospect-tide-20261231.json)
