# Does a rounded river split lose water?

[Sturgeon lab notebook](https://tripofisch.com/sturgeon/lab-notebook/routing-precision-20261226.html) · River budgets and transport · 2026-12-26 · completed

The release audit found a precision loss before routing. The corrected publisher retains precision through the split. Controlled checks cover the flow partition.

## Question

Can rounding before distribution affect conservation at a branch?

## Method

Review the controlled discharges on Rhine topology in 351bd629 and the point at which values were rounded.

## Measured

See the measured quantities, checks and units in the result and attached evidence.

## Results

The release audit found a precision loss before routing. The corrected publisher retains precision through the split. Controlled checks cover the flow partition.

## Physics

This check isolates the stated mechanism or implementation. Other processes are held outside its scope.

## Prediction

No independent forecast skill is inferred.

## Decision

Keep the precision correction.

## Limitations

Only numerical conservation was tested. No field calibration was changed.

## Reproduction

Use the linked report and checks for the specified revision. The retained source is an audit trail. Exact input files and the original browser session may be unavailable.

## Record history

- 2026-12-27 · Retrospective write-up on 27 December 2026 from preserved reports and evidence. The study date identifies the original review. This page was added later and is not evidence of advance registration.

[Evidence and original files](https://tripofisch.com/sturgeon/lab-notebook/routing-precision-20261226.html#evidence) · [Record](https://tripofisch.com/sturgeon/lab-notebook/records/routing-precision-20261226.json)
