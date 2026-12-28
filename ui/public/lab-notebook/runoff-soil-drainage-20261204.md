# Gravity drainage is conservative; returning all of it creates too much creek flow

[Sturgeon lab notebook](https://tripofisch.com/sturgeon/lab-notebook/runoff-soil-drainage-20261204.html) · Weather and runoff · 2026-12-04 · completed

Adding gravity drainage and delayed return improved February RMSE and timing, but produced excessive volume and worsened January and November. The transferable lesson is to resolve the fate of drained water rather than assume it all returns to the gauge.

## Question

Does continuous drainage above field capacity and a conservative delayed-return store improve runoff across wet winter and dry autumn conditions?

## Method

Freeze the drainage and delayed-return cases before scores and before additional February gauge acquisition. Preserve earlier CN, static-soil, persistence, observation and time arrays exactly.

Solve hourly soil drainage analytically across field capacity, saturation and exhaustion; either export drainage explicitly or feed it to a conservative linear reservoir.

Use external generic recession priors, not a fitted Dry Creek recession. Initialize groundwater separately for each evaluation from pre-origin flow; no second constant baseline is added in return cases.

Audit unsupported components by unique SSURGO component keys. This notebook is a retrospective write-up of the completed frozen-plan experiment.

## Measured

Matched discharge error, volume, peak and recession timing; soil-component coverage; exact numerical water closure; independent ODE and score reconstruction.

## Results

February static-soil RMSE 16.524 fell to 13.827 m3/s with delayed return; persistence was 26.799. Peak error improved from 25 hours early to 7 hours early, half-recession from 8 hours early to 3 hours early.

February MAE worsened from 7.17 to 7.40 m3/s; peak remained low at 86.04 versus 145.41 m3/s; covered volume was 37.20 versus 29.52 million m3 observed.

January RMSE worsened from 10.873 to 13.121 m3/s; volume became 49.83 versus 23.06 million m3 observed. November Stage IV RMSE worsened from 13.396 to 30.007 and from 0.650 to 3.367.

Only 3/36 drainage sensitivities beat static storage in January and 4/36 in February. All cases remain reported; none is promoted as the best parameter set.

Unsupported area totals 21.457%: exposed rock 14.362%, named soils lacking usable profiles 2.481%, unnamed components 1.829%, water 1.457%, mined land 1.233%, riverwash 0.095%. Rock is not automatically directly connected impervious land.

Nineteen tests including prior storage tests passed. A separate 100-case ODE check agreed within 2.59e-8 mm; soil-plus-reservoir evaluation budgets closed within 2e-13 mm. Compute used 1.172 CPU seconds and 30.68 MB peak memory.

## Physics

The tested analytic kernel drains above mapped field capacity, respects storage and ET bounds, and conserves delayed-return water. Unknown soil and regulated water remain explicit; all drainage reaching the creek is an unvalidated structural assumption.

## Prediction

The primary improved February RMSE by 16.3% over static storage, but worsened January by 20.7% and substantially worsened November. February volume still overshot by 26.0%; no transferable production settings were demonstrated.

## Decision

Retain the reusable physical kernel. Do not promote the all-return settings or select a favorable sensitivity after seeing scores. Constrain deeper storage, channel loss, connectivity and operations.

## Limitations

January and February are separately initialized evaluations, not one continuous groundwater budget. Generic recession times are not locally identified coefficients.

Daily gridMET rainfall limits the meaning of subdaily peak improvements. Only February has a complete identifiable timing comparison.

Lake Amador regulation, imports, irrigation and unknown drainage connectivity are absent as actual event histories. Mapped soil parameters cannot explain those operations.

A descriptive no-horizon audit was corrected from 16.362% to 16.433% using unique component keys; model profiles, scores and original compute bytes were unchanged.

## Reproduction

Decompress tools/validation/runoff_drainage/results/inputs.json.gz to drainage-inputs.json, then run: python tools/validation/runoff_drainage/run.py drainage-inputs.json tools/validation/runoff_drainage/plan.json NEW_OUTPUT_DIRECTORY

Exact source, input, plan, code and result hashes are retained in the execution receipt and source manifest.

## Record history

- 2026-12-04 · Retrospective notebook write-up. Reports the February improvement alongside January and November harms, with the corrected descriptive soil audit.
- 2026-12-05 · Reviewed explicit physics, prediction and decision badges during the publication audit. Removed automatic keyword inference, which could mistake negated gains or retention of a control for candidate success. Original measurements, result prose and evidence are unchanged.

[Evidence and original files](https://tripofisch.com/sturgeon/lab-notebook/runoff-soil-drainage-20261204.html#evidence) · [Record](https://tripofisch.com/sturgeon/lab-notebook/records/runoff-soil-drainage-20261204.json)
