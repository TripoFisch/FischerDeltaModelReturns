# Which connections add salt to Old River after restart?

[Sturgeon lab notebook](https://tripofisch.com/sturgeon/lab-notebook/old-river-budget-20261227.html) · Delta salinity · 2026-12-27 · completed

The first-day average increased 40.16 µS/cm. Nodes 72 and 97 contributed +22.80 and +22.41 respectively and were positive on all ten starts. At 72, exporting fresher water contributed +15.96. At 97, channel 115 contributed +43.90 before offsets.

## Question

Which paths account for the first-day increase in the 35 connected channels?

## Method

At each solver step subtract the previous volume-weighted channel mean from the conductivity at each face. Multiply by the signed volume crossing the face and divide by the new total volume. Sum the contributions by node. Keep volume and mass closure terms separate.

For inflow at junctions 72 and 97 apportion the mixed concentration by incoming volume, with local input separate. For export use the departing face. Require the two independently logged node budgets to agree.

## Measured

Mean change in conductivity in µS/cm at ten primary starts over hours 0–24, 24–48 and 48–119 where available.

## Results

The first-day average increased 40.16 µS/cm. Nodes 72 and 97 contributed +22.80 and +22.41 respectively and were positive on all ten starts. At 72, exporting fresher water contributed +15.96. At 97, channel 115 contributed +43.90 before offsets.

## Physics

The diagnosed increase includes selective removal of fresh water. It cannot be explained by net inflow alone.

## Prediction

No change to forecast skill was tested.

## Decision

Keep the current control. Test the source of the returning water separately before changing any flux.

## Limitations

These are signed contributions to the mean, not independent loads. The original instrumented replay required working archives on the compute host. Only compact results and the closure checks are attached.

## Reproduction

Run python verify_diagnostics.py from the thirtyfirst directory. This checks the exported budgets, not a fresh solver run.

## Record history

- 2026-12-27 · Retrospective write-up on 27 December 2026 from preserved reports and evidence. The study date identifies the original review. This page was added later and is not evidence of advance registration.

[Evidence and original files](https://tripofisch.com/sturgeon/lab-notebook/old-river-budget-20261227.html#evidence) · [Record](https://tripofisch.com/sturgeon/lab-notebook/records/old-river-budget-20261227.json)
