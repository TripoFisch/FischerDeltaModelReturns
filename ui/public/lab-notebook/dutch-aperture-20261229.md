# How much does narrowing the mouth change the peak tidal discharge?

[Sturgeon lab notebook](https://tripofisch.com/sturgeon/lab-notebook/dutch-aperture-20261229.html) · Bay and coastal interfaces · 2026-12-29 · completed

A basin that can store and return tidal water reproduces much more of the measured peak-flow response than a fixed head calculation.

## Question

Can the native gate law and a conservative basin reproduce the physical M1000 response at several effective aperture sizes, including separate flood and ebb peaks?

## Method

Use Delft Hydraulics Z88 printed p. 4.25 Figure 4.17 and the preceding definition. Retain only legible M1000 circles for direct discharge and upward triangles for tidal storage estimates. Keep categories separate. Do not digitize the smooth curve, mathematical models or ambiguous overlapping points. Record raster axis calibration, mark ambiguity and reading sensitivity before running response predictions.

Compare fixed head, an equilibrium storage response, and a momentum-and-storage basin with quadratic opening resistance using the native law or an independently checked equivalent. Use reported representative basin dimensions and tidal forcing, with alternative cases fixed before calculation. A later protocol will fix parameters after the archive and digitization checks. No fitted amplitude from the comparison points. Check numerical exchange and energy over periodic cycles.

Normalized peak flow must refer to the preconstruction geometry. Keep the 1:40 flume's local effective area separate from bulk hydraulic area. The abscissa in Figure 4.17 already incorporates a discharge coefficient. Do not multiply by a second such coefficient or adjust the effective area from the comparison result.

## Measured

Report residuals by direction and measurement type at every eligible point. Check sensitivity to uncertain tide, mouth location, stage and graphical reading. No apparent agreement can establish performance for a different layout or date. Withhold an exact historical replication unless the complete test settings are identified.

## Results

Across 13 direct M1000 observations the average absolute discrepancy was 0.304 of the original peak for fixed head, 0.047 for storage alone and 0.050 for the main inertia and drag case.

An independent OS4 tide shape with incremental opening loss gave 0.039 on direct flow and 0.029 on twelve separate stage-rate estimates. Errors remained larger on ebb, 0.055 direct against 0.020 on flood.

Allowing the whole basin area into the calculation improved a ratio score but overestimated the pre-project tidal exchange. Only three direct points in the OS4 incremental test were inside the reading allowance.

The cycle energy discrepancy was below two parts in ten trillion of drag work. A doubled time resolution changed the primary peak ratios by less than 0.0001.

## Physics

Storage changes the available driving head as a barrier narrows. The plotted cases combine construction stages with incomplete records of forcing and partition settings.

## Prediction

Useful physical evidence, with no independent issued forecast in this comparison.

## Decision

Retain the nonlinear storage response for further testing. Do not infer a barrier setting, an optimal basin area or a modern forecast score from these ratios.

## Limitations

The published chart combines several changing sections and different model types. It contains neither raw replicate time series nor a full test manifest.

A physical model test cannot authorize an operational change. No deployment.

## Reproduction

Run quickcheck.py for the compact numerical audit, then use the linked replay guide for the complete computation. The input index distinguishes historical publications, station files and code identities.

## Record history

- 2026-12-29 · Registered hypotheses, calendar and acceptance rules before the calculation.
- 2026-12-29 · Retain the nonlinear storage response for further testing. Do not infer a barrier setting, an optimal basin area or a modern forecast score from these ratios.

[Evidence and original files](https://tripofisch.com/sturgeon/lab-notebook/dutch-aperture-20261229.html#evidence) · [Record](https://tripofisch.com/sturgeon/lab-notebook/records/dutch-aperture-20261229.json)
