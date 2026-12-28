# Mapped soil storage improves Dry Creek runoff, with an important coverage gap

[Sturgeon lab notebook](https://tripofisch.com/sturgeon/lab-notebook/runoff-soil-storage-20261204.html) · Weather and runoff · 2026-12-04 · completed

A continuous mapped-soil storage experiment substantially reduced runoff error against the CN77 fallback. It beat persistence in January but lost to persistence in both November events, and much of its remaining runoff came from unparameterized land.

## Question

Can independently mapped soil storage and loss reduce excessive runoff without selecting parameters from event outcomes?

## Method

Use official SSURGO components at all 210 actual catchment points: 96 mapunits and 166 usable profiles. Integrate water capacity and harmonic vertical conductivity to 1 m or shallower reported bedrock.

Freeze representative conductivity, initial field capacity and unchanged CN77 on unsupported land as the primary; retain all 27 conductivity, initialization and unsupported-area sensitivities.

Keep the existing 842.9 km2 catchment and 7.9-hour triangular routing. Compare on identical quality-controlled observation hours under observed Stage IV, MRMS and gridMET forcing.

The study plan preceded its soil scores and January gauge acquisition. This notebook is a retrospective write-up; November events were reused and January is temporal-transfer evidence at the same gauge, not guaranteed untouched validation.

## Measured

Matched RMSE, MAE, volume, peak, observation support, mapped soil coverage and numerical soil/routing water closure.

## Results

January: CN RMSE 29.256, soil 10.873, persistence 18.213 m3/s on 743/744 hours. Soil MAE was 4.53 versus CN 10.98 and persistence 6.65.

November 18 Stage IV: CN 62.635, soil 13.396, persistence 1.583 m3/s. Native MRMS: CN 68.152, soil 16.942 on the same 73/120 hours.

November 29 Stage IV: CN 3.168, soil 0.650, persistence 0.086 and raw NWM 0.441 m3/s. Native MRMS soil RMSE was 1.014 on the same 91/91 hours.

January soil volume remained low: 14.88 versus 23.06 million m3 observed; peak 55.81 versus 102.22 m3/s. Gaps or tied peaks censored timing claims.

Usable soil profiles cover 78.54% of the catchment. The unsupported 21.46%, left at CN77, supplies 89.46% of predicted January storm-excess volume. This limits the physical meaning of improved total scores.

All 27 sensitivities beat CN and persistence in January, but they are structural sensitivities, not probability-calibrated ensembles. Eight focused tests and independent reconstruction of 978 metric values passed.

## Physics

The research model carries soil deficit through dry periods, constrains ET by available water, and preserves unsupported soil area explicitly. It lacks dry-weather gravity drainage and groundwater return, so this is a limited storage/loss model.

## Prediction

January RMSE improved from 29.256 to 10.873 m3/s versus persistence at 18.213. November improved against CN but remained worse than persistence and, where available, raw NWM. No issued forecast skill is established.

## Decision

Retain the conservative soil kernel for research; do not promote the primary configuration. Resolve unsupported area and drainage/connectivity while preserving all negative comparisons.

## Limitations

Mapped soil properties are estimates, not observed initial water state. Unsupported area is not renormalized away or assumed impervious.

A convenient StreamCat product covered the wrong drainage area and was rejected. No correctly matched imperviousness layer was obtained.

Observed/revised weather, uniformly distributed daily PET/rain, a regulated basin and unresolved operational boundaries prevent an as-issued forecast or subdaily timing claim.

## Reproduction

Decompress tools/validation/runoff_storage/results/inputs.json.gz to storage-inputs.json, then run: python tools/validation/runoff_storage/run.py storage-inputs.json tools/validation/runoff_storage/plan.json NEW_OUTPUT_DIRECTORY

The source manifest and execution receipt retain exact input, code, plan and output hashes. Independent analysis is provided in the same subtree.

## Record history

- 2026-12-04 · Retrospective notebook write-up from the completed soil-storage study and retained original evidence; no new experiment or preregistration is implied.
- 2026-12-05 · Reviewed explicit physics, prediction and decision badges during the publication audit. Removed automatic keyword inference, which could mistake negated gains or retention of a control for candidate success. Original measurements, result prose and evidence are unchanged.

[Evidence and original files](https://tripofisch.com/sturgeon/lab-notebook/runoff-soil-storage-20261204.html#evidence) · [Record](https://tripofisch.com/sturgeon/lab-notebook/records/runoff-soil-storage-20261204.json)
