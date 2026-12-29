# Do the published A8 curves agree with the table?

Can the cumulative water and sediment series be reconciled with the table of mean daily rates using the printed units and legend?

## Design

The cover and DOI identify the USGS title as [Scientific Investigations Report 2022–5113](https://doi.org/10.3133/sir20225113) despite the different PDF filename and early plan citation. The table footnote explicitly says sample-based means and standard errors, not regression slopes. These source corrections leave the downstream budget test unchanged. An initial view shows both plotted series falling, but it also suggests a disagreement between the table, legend and cumulative axes. Treat this as an exploratory reproducibility check.

Read the figure on PDF page 86 on two raster grids using its printed axis rectangle and line colors. Locate values near the red period separators and last reported date. Compare signed amounts with table 7 integrated using the listed days. Keep water on the right axis (10⁶ m³) and sediment on the left (t) in the primary read. Separately test whether the shape of each curve matches the other listed quantity, by normalizing both to end-to-end values. Do not relabel or edit the published figure. Allow for gaps by measuring the effective duration implied by the printed water curve, but never count it as an actual record of outages.

Use the printed means as the basis for a volume sensitivity only if their own units and direction are independently confirmed by the text. Include one sensitivity using only displayed water endpoints as printed. Treat mean rate times days and the end of a trace with gaps as different objects. Do not invent daily observations.

## Evidence and decision

For the image check require visibility in both renderings, both signs verified in the report and endpoints agreeing within 2% of the plotted vertical range across rendering scales. Flag differences outside twice the reported standard error times the listed duration plus 2% of the relevant axis range. Preserve incompatible values. No reassignment of the figure’s series can authorize prediction.

## Calendar and protection

Sturgeon 2.1.3. Use the isolated local Proxmox guest, one CPU and 3 GiB. Read only public historical 2016–17 measurements and agency documents in this study. Remote data collection is limited to 12 scoped HTTPS calls to USGS within 10:55–11:25 UTC on 29 December 2026, separated by at least 8 seconds, stopping on any quota indication, and at most one public USGS synthesis report. Numeric processing is offline. Keep originals private, and never use 2025, C97, protected data, operational state, website or production resources.

## Limits

This check uses related summaries from the same project, not independent observation. Aggregate consistency or a mismatch cannot quantify instrument or reporting bias.
