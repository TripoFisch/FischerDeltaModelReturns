# Does a partially flooded field need its own storage curve?

[Sturgeon lab notebook](https://tripofisch.com/sturgeon/lab-notebook/delta-fine-storage-20261230.html) · Bay-Delta water pathways · 2026-12-30 · completed

Eight height slices helped identify nearly submerged fields but made the broader flood outline worse. Keep them out of the solver.

## Question

Can we model flooded fractions inside a grid cell without changing its storage when fully wet?

## Method

Compare flat beds with full and compressed distributions of measured terrain height. Verify the volume inversion before scoring the photographs.

## Measured

Measure volume closure, paired classifications on withheld tiles, and the intermediate date of the 1986 flood recession.

## Results

After correcting the grid position we had 99 to 108 terrain heights per field cell. The inverse storage calculation passed 600 tests with a maximum relative discrepancy below 6 parts in 100 trillion.

On April 6, 2,755 cells had enough satellite evidence. The March outline missed 525 majority-water classifications. Volume interpolation missed 105 on a flat bed, 101 with the full terrain, 115 with mean-preserving terrain and 114 with eight slices.

At 90% water coverage the corresponding counts were 502, 223, 120, 121 and 123. Across six dates the eight-slice approximation increased spatial errors from 497 to 553 on the majority test and reduced them from 1,005 to 559 on the stricter test. It missed 32 late classifications versus four on the flat bed for the stricter test.

## Physics

Equal-area elevation slices keep the full-depth volume when their mean equals the modeled bed. At shallow depths, redistributing that volume across a sloped surface changes the flooded fraction.

## Prediction

The primary candidate failed one of two definitions. A reconstruction between known dates cannot establish forecast skill.

## Decision

Reject a new default. Check how the original active ground was selected and whether survey-only estimates can represent the photograph without shifting the elevation of an entire cell.

## Limitations

The observed endpoint images were used to estimate storage. Modern ground measurements can differ from the 1986 terrain. The current flat bed represents only the selected ground inside each cell.

## Reproduction

Rebuild the private New Hope terrain and image cache as described in new_hope_events_20261230. Run storage.py and then evaluate.py with that directory as its single argument. The code verifies the corrected scene receipts and survey digest.

## Record history

- 2026-12-30 · Registered before evaluation.
- 2026-12-30 · Reject a new default. Check how the original active ground was selected and whether survey-only estimates can represent the photograph without shifting the elevation of an entire cell.

[Evidence and original files](https://tripofisch.com/sturgeon/lab-notebook/delta-fine-storage-20261230.html#evidence) · [Record](https://tripofisch.com/sturgeon/lab-notebook/records/delta-fine-storage-20261230.json)
