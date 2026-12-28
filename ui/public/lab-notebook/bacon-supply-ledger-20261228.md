# Which channels actually bring salt to Bacon Island and Holland Cut?

[Sturgeon lab notebook](https://tripofisch.com/sturgeon/lab-notebook/bacon-supply-ledger-20261228.html) · Delta salinity · 2026-12-28 · completed

Holland Cut supplies most of the conductivity reaching junction 97. Reversals can hide how little net water was delivered.

## Question

If splitting the island itself changes very little, where is the incoming water and conductivity load coming from?

## Method

Trace both directions of every channel entering junctions 99 and 97, both ends of 106 at Bacon Island and intermediate junctions, for all four frozen control replays. Capture flow times donor conductivity at actual transport substeps. Account for non-channel inputs separately and compare to the mixed node balance. Report direction, gross and net exchange, saltiest and largest contributors, and simultaneous routing into a downstream channel where a mixed junction supports it. Compare by start and 25-hour block. Inspect whether the same water can simply be returning after a reversal.

## Measured

The extra observation must not change a single prediction or the original salt budget. Attribute only local, instantaneous shares. If there is an unmapped non-channel residual or separate split ports, disclose it and do not make a unique upstream origin claim. Never interpret a gross tidal load as fresh net salt import. A physical explanation must survive all four starts. No change to a forecast from a ledger alone.

## Results

The gross tracer contribution of 117 to 115 was 88.5% to 90.0%. At junction 97, 115 supplied 73.0% to 73.6% of tracer delivered to 111.

In the November 2 run 218.8 million m³ entered 99 from 117 and 221.8 million went back. The net tracer delivery toward 99 was positive.

At the north end of the Bacon reach 107 and 108 together supplied more than 98% of the gross incoming tracer. The small remaining non-channel input is recorded separately.

## Physics

The signed water and conductivity budgets differ. Tidal water can return at another concentration.

## Prediction

The four instrumented replays matched the original station predictions and budget exactly. They add no predictive skill.

## Decision

Trace initial inventory, return flow and external supply above 117 before changing the split. Nothing was deployed.

## Limitations

These are immediate donor shares with mixed junctions. They cannot identify the ultimate source of salt or prove its concentration was wrong.

Use the bay_tidal_flux_20261228 history and unchanged grouped control. September 3, October 3 and November 2 have measured future boundary conditions. November 19 has only 332 hours and sparse records. Conductivity times volume is a model tracer quantity. No source-specific measurements or matched DSM2 salt forecast. Keep held-out archives and production untouched.

## Reproduction

Use the frozen plan and field report in tools/validation/bay_fork_pressure_20261228. The scores can be checked from the archived arrays with Python, NumPy and pytest. Mapping dependencies are in receipts.json. The full runs also require the private offline packages and matching compiled solver.

## Record history

- 2026-12-28 · Registered before examining new results.
- 2026-12-28 · Completed on the research guest. Trace initial inventory, return flow and external supply above 117 before changing the split.

[Evidence and original files](https://tripofisch.com/sturgeon/lab-notebook/bacon-supply-ledger-20261228.html#evidence) · [Record](https://tripofisch.com/sturgeon/lab-notebook/records/bacon-supply-ledger-20261228.json)
