# Continuing land and salinity state without changing the trajectory

[Sturgeon lab notebook](https://tripofisch.com/sturgeon/lab-notebook/20261204-land-state-restart.html) · Coupling and restart · 2026-12-04 · completed

Stateful land transport can now be saved, branched and continued with its soil-salt history and accounting intact. Three synthetic cases exactly reproduce an uninterrupted run. This enables longer experiments; it does not by itself improve observed salinity.

## Question

Does a resumed simulation give the same channel and land state as a continuous simulation, including soil inventory and exchange accounting?

## Method

Retrospective write-up of a completed synthetic continuity experiment, not an independent field-validation trial.

Snapshot soil salt inventory, transfer accumulators, salt-balance ratios and the window clock along with transport state.

Check compatibility of physical IDs and geometry, time, concentration units, parameters, water inventory and numerical schemes before restoring.

Compare uninterrupted runs with resumed and independently branched runs under reversing flow, a pond and an exchanging wet flooded cell, for three land laws.

## Measured

Maximum channel concentration and internal-state differences between uninterrupted and resumed trajectories.

Soil salt inventory residual in the model's conductance-times-volume units.

Independence of snapshot branches and rejection of incompatible restorations.

## Results

All three synthetic land-law cases reproduce uninterrupted concentration and state exactly: the measured maximum difference is zero.

The largest soil inventory residual is 2.04e-10 conductance-times-volume units.

Branches retain independent state and incompatible snapshots are rejected.

The previous driver rejected stateful continuation; it was not silently resetting operational runs.

## Physics

Preserving inventories, exchange history and the model clock is necessary for physically consistent continuation. The experiment verifies continuity of the existing equations and state.

## Prediction

No new observed-salinity skill is demonstrated. The result makes controlled initialization and longer stateful experiments possible without changing their trajectory at a restart.

## Decision

Keep complete, validated snapshots and use them for controlled stateful experiments. Continue investigating the actual channel-land exchange and salinity errors separately.

## Limitations

Synthetic flow and salt cases do not establish realism of the land equations or field parameters.

Fixed soil-water volume and the existing lagged channel-to-land exchange remain limitations.

Conductivity-derived inventory units must not be presented as measured salt mass without the required conversion and chemistry assumptions.

## Reproduction

Follow the restart API and regression instructions in the land-restart contract.

Retain identical physical parameters and starting state when comparing uninterrupted and resumed branches.

## Record history

- 2026-12-04 · Retrospective public-notebook write-up of the completed December 4 synthetic continuity experiment.
- 2026-12-05 · Reviewed explicit physics, prediction and decision badges during the publication audit. Removed automatic keyword inference, which could mistake negated gains or retention of a control for candidate success. Original measurements, result prose and evidence are unchanged.

[Evidence and original files](https://tripofisch.com/sturgeon/lab-notebook/20261204-land-state-restart.html#evidence) · [Record](https://tripofisch.com/sturgeon/lab-notebook/records/20261204-land-state-restart.json)
