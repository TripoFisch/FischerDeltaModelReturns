# Do the published A8 curves agree with the table?

[Sturgeon lab notebook](https://tripofisch.com/sturgeon/lab-notebook/alviso-curves-20261229.html) · Bay and coastal interfaces · 2026-12-29 · completed

The plotted water trace and the period means agree on net intake but disagree substantially on timing and scale.

## Question

Can the cumulative water and sediment series be reconciled with the table of mean daily rates using the printed units and legend?

## Method

The cover and DOI identify the USGS title as [Scientific Investigations Report 2022–5113](https://doi.org/10.3133/sir20225113) despite the different PDF filename and early plan citation. The table footnote explicitly says sample-based means and standard errors, not regression slopes. These source corrections leave the downstream budget test unchanged. An initial view shows both plotted series falling, but it also suggests a disagreement between the table, legend and cumulative axes. Treat this as an exploratory reproducibility check.

Read the figure on PDF page 86 on two raster grids using its printed axis rectangle and line colors. Locate values near the red period separators and last reported date. Compare signed amounts with table 7 integrated using the listed days. Keep water on the right axis (10⁶ m³) and sediment on the left (t) in the primary read. Separately test whether the shape of each curve matches the other listed quantity, by normalizing both to end-to-end values. Do not relabel or edit the published figure. Allow for gaps by measuring the effective duration implied by the printed water curve, but never count it as an actual record of outages.

Use the printed means as the basis for a volume sensitivity only if their own units and direction are independently confirmed by the text. Include one sensitivity using only displayed water endpoints as printed. Treat mean rate times days and the end of a trace with gaps as different objects. Do not invent daily observations.

## Measured

For the image check require visibility in both renderings, both signs verified in the report and endpoints agreeing within 2% of the plotted vertical range across rendering scales. Flag differences outside twice the reported standard error times the listed duration plus 2% of the relevant axis range. Preserve incompatible values. No reassignment of the figure’s series can authorize prediction.

## Results

Reading the water legend against the right axis gives about 234 million m³ over the visible endpoints. Periods A, B and D differ from the mean-times-duration calculation by more than the prespecified tolerances.

The largest water reading change between render scales was 0.28% of the plotted range. Reading the sediment axis as printed also failed in all four periods. After normalizing shapes, each curve resembles the opposite quantity more closely.

No label was changed. Missing intervals, units, figure conventions and rating issues remain unresolved. The DOI and printed report identify SIR 2022–5113.

## Physics

The summary and figure originate from one study. A shape resemblance does not establish which series or axes are in error.

## Prediction

The plotted water history cannot verify the time-resolved gate exchange or calibrate the model.

## Decision

Keep the printed units and labels visible. Restrict the table to an order-of-magnitude budget test and seek the underlying 15-minute series.

## Limitations

This check uses related summaries from the same project, not independent observation. Aggregate consistency or a mismatch cannot quantify instrument or reporting bias.

A physical model test cannot authorize an operational change. No deployment.

## Reproduction

Run quickcheck.py for the compact numerical audit, then use the linked replay guide for the complete computation. The input index distinguishes historical publications, station files and code identities.

## Record history

- 2026-12-29 · Registered hypotheses, calendar and acceptance rules before the calculation.
- 2026-12-29 · Keep the printed units and labels visible. Restrict the table to an order-of-magnitude budget test and seek the underlying 15-minute series.

[Evidence and original files](https://tripofisch.com/sturgeon/lab-notebook/alviso-curves-20261229.html#evidence) · [Record](https://tripofisch.com/sturgeon/lab-notebook/records/alviso-curves-20261229.json)
