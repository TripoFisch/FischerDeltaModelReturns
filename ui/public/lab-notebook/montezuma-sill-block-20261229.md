# Does returning one delayed flow to each outlet destabilize the side channel?

[Sturgeon lab notebook](https://tripofisch.com/sturgeon/lab-notebook/montezuma-sill-block-20261229.html) · Suisun Marsh · 2026-12-29 · completed

The large difference in side-channel flow persists with prescribed outlet levels and the network disconnected. Returning delayed flows can alter an unstable solution further.

## Question

Do the Dutch branch shares diverge inside the core solver or when the host model commits predicted flows?

## Method

Compare directly prescribed levels with unweighted and weighted return flows, keeping or averaging the individual open faces. Use a private unmodified copy of the grid kernel.

## Measured

Net and reverse flow, volume closure, level swings, division of flow and substeps under matched boundary conditions.

## Results

All 74 runs completed. Still water stayed exactly still. Every full-width rectangle gave a side share of 38.4615%, as its width requires. Direct prescribed levels were invariant to regrouping within the 0.05-point limit.

At a 0.10 s interval and 960 s elapsed the direct A1 calculation sent 22.50% to the branch with semi-implicit pressure and 3.23% with explicit pressure. With weighted, grouped outlet exchange these became 22.74% and 3.17%. On direct D1 the two results passed the steady screen yet disagreed at 21.28% and 3.11%.

For the sudden expansion, directly imposed levels gave 32.91% and 7.37%. Explicit results changed to 11.85% when weighted outlet totals were imposed and −3.31% when each face was weighted separately. All six explicit expansion controls failed steadiness at that interval.

A 0.025 s network interval shifted the directly imposed explicit A1 share to 21.32%, still unsettled. The direct semi-implicit result stayed near 22.49%. The direct explicit expansion also recovered to 30.88% but remained unsettled.

The budgets closed well inside one part per million in the completed final windows. Preserving total water does not guarantee a correct split.

## Physics

The main discrepancy is inside the two-dimensional step, before any full-network return. Regrouping and delaying predicted discharges can compound the expansion error. A correct full rectangle cannot detect this defect.

## Prediction

The control is deterministic and uses approximate laboratory levels. It only locates a numerical cause. The side fraction has not been used to select a scheme.

## Decision

Withhold any transfer to the field. Test the explicit acoustic step and its shortened final interval before considering changes to coupled boundaries.

## Limitations

The reduced coupling deliberately bypasses the whole-network Newton solve. The prescribed tail levels are laboratory approximations.

## Reproduction

Use python -Bu sill_block.py build in isolated scratch. Run python -Bu sill_block.py explicit 1200 and python -Bu sill_block.py semi 1230, repeating unfinished batches if required. Then run python -Bu sill_block_score.py. The Rust import warning for an unused type is benign. The input and executable hashes are checked on resumption.

## Record history

- 2026-12-29 · Registered before inspecting the new numerical results.
- 2026-12-29 · Finished the prescribed-level isolation study. Both the independent grid discrepancy and additional expansion sensitivity are preserved.

[Evidence and original files](https://tripofisch.com/sturgeon/lab-notebook/montezuma-sill-block-20261229.html#evidence) · [Record](https://tripofisch.com/sturgeon/lab-notebook/records/montezuma-sill-block-20261229.json)
