# Changing what salinity transport conserves

[Sturgeon lab notebook](https://tripofisch.com/sturgeon/lab-notebook/salinity-conductance-mixing.html) · Delta salinity · 2026-12-04 · completed

A conductance proxy changes mixing materially and passes independent inventory checks, but observed error changes are mixed. Western improvements coexist with repeated Middle River and Emmaton regressions. Physically motivated representation changes still need independent chemistry and regional validation.

## Question

Does carrying limiting equivalent conductance, kappa, instead of linearly mixing measured electrical conductivity improve the same transport forecasts?

## Method

Convert each source and origin cell/node/pool/ground value separately using the fixed regional empirical relation and declared dilute-water bridge; retain water, geometry, dispersion and analysis settings.

Run EC-free, EC-initialized, kappa-free and kappa-initialized branches for four fixed 14-day windows. This changes post-origin transport; historical warmup remains EC in this experiment.

Use the same eight withheld stations and observation masks for every branch; explicitly audit carried inventory at actual transport substeps.

This is a retrospective notebook write-up. Three windows were already scored; the then-reserved October 18 window overlapped legacy exploration and was not absolutely untouched validation.

## Measured

Matched daily absolute and relative EC errors, all station/day harms and quarter-hour scores.

Conversion roundtrip error, exact original-branch parity, independent carried-inventory residuals and separate water residuals.

## Results

For initialized transport, EC to kappa changed absolute daily MAE from 538.76 to 509.40 uS/cm in the storm, 626.95 to 638.85 in October 3, 514.47 to 574.73 in November 2, and 581.55 to 559.98 in October 18.

Relative error improved only in the storm: 12.85% to 12.45%. It worsened from 15.23% to 16.95%, 13.74% to 16.27%, and 10.94% to 11.44% in the other cases.

Port Chicago improved 4.6–5.8% in all four cases, while Emmaton worsened 21.6–38.6% and Middle River worsened 3.7–8.6%. Seven of eight stations worsened in November 2.

An equal-volume 100/25,000 uS/cm mixing example gives 12,550 under EC averaging versus 13,258.1 after kappa averaging and conversion back. That example is mathematical, not an observed field validation.

The original branches reproduced 346,752 previous quarter-hour values exactly. Maximum roundtrip error was 1.87e-9 uS/cm; the largest independent carried-inventory residual was 1.71e-9 of gross throughput.

## Physics

The experiment distinguishes conserving the selected proxy from changes in EC caused by nonlinear mixing. Neither EC-volume nor kappa-volume is kilograms of dissolved salt; the empirical conversion still needs source-specific chemistry evidence.

## Prediction

The representation has a real numerical and physical effect, but no broad predictive improvement was established. Absolute coastal gains can conceal relative and interior-station harms.

## Decision

Retain the research implementation and independent budget auditor. Test a fully consistent warmup next and seek independent ionic/chloride constraints before changing production chemistry or retuning dispersion.

## Limitations

The experiment does not carry kappa through the original warmup or derive kappa-space assimilation.

All modeled ground remained dry. Water residuals are retained and are not called exact closure.

Known archived forcing, old geometry, depth averaging and uncertain drainage chemistry limit forecast interpretation.

## Reproduction

The frozen plan, suite, source materialization and raw trace hashes are linked in transport_followup.md and its receipt.

Run the native numerical fixtures before the fixed four-event suite; one CPU and 8 GiB. The completed suite used 808.15 CPU seconds and about 1.20 GB peak memory.

## Record history

- 2026-12-04 · Retrospective entry documenting the existing constituent comparison, including failures and limits; no new preregistration claimed.
- 2026-12-05 · Reviewed explicit physics, prediction and decision badges during the publication audit. Removed automatic keyword inference, which could mistake negated gains or retention of a control for candidate success. Original measurements, result prose and evidence are unchanged.

[Evidence and original files](https://tripofisch.com/sturgeon/lab-notebook/salinity-conductance-mixing.html#evidence) · [Record](https://tripofisch.com/sturgeon/lab-notebook/records/salinity-conductance-mixing.json)
