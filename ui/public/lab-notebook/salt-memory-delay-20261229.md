# Would a bad final sample or missing day overturn those results?

[Sturgeon lab notebook](https://tripofisch.com/sturgeon/lab-notebook/salt-memory-delay-20261229.html) · Bay-Delta water pathways · 2026-12-29 · completed

Missing one day reliably disabled the extra station estimate. Shifting earlier observations did not cure its outliers.

## Question

Raw station values can be delayed, recent readings can be bad, and a conditional hydraulic start has already seen some of those measurements.

## Method

Test no point adjustment when sensors are stale, a prior day holdback, one-quarter-hour timestamp perturbations, coherent ±3% scale stress, and a single 30 percent upward spike or missing last measurement. Keep each stress in the observation layer. Retain original wins and failures and isolate the eight excluded sensors. Do not reinterpret point results as improved mass transport.

## Measured

Use each of the original six dated launches plus September 18, with the first observed result used only after sealing every raw prediction for that launch. Do not let a later initialization train an earlier issue. Require at least 24 valid target readings per scored band and the previous support rule of 126 occupied hours in seven days and a recent reading before any adjustment. Preserve the physical model elsewhere. Measure magnitude, excluded stations, paired hold, deletion of each entire station or start and DSM2 QUAL at five and seven sites on the matching three launches. Keep first five days, week two and day 14 separate. Retain the original seven-window 5 percent station stress gate. Show unmodified control results on identical samples. No direct promotion on known data.

## Results

A missing day left no eligible adjustment, recovering 433.93 µS/cm exactly. A missing final sample gave 389.55 for the local-weight method and a 30% high final observation gave 389.64 against 389.61 nominal.

Coherent prior scale changes gave 389.51 to 390.41 and clock shifts gave 388.56 to 391.04. Every partial-data stress still had at least 55 whole-period losses over 5%.

## Physics

Many observations stabilize a day-rate estimate. This does not protect the model from a coherent spatial or seasonal error.

## Prediction

The no-eligible-sites case initially exposed a missing branch in the test driver. A direct hydraulic identity was added before repeating all eight scenarios.

## Decision

Keep the fallback and explicit sensor checks in research. Do not use this alone as a public meter product.

## Limitations

Development test for an optional meter estimate, separate from transport. Seven earlier dates and comparisons have been examined already. The purely historical instrument forecasts use only prior readings. A prediction with a hydraulic input has later boundary information and is conditional. Reporting delay, seasonal dependence and shared sensors prevent interpreting the total as independent samples. No unmonitored location acquires skill from a successful meter.

Development test for an optional meter estimate, separate from transport. Seven earlier dates and comparisons have been examined already. The purely historical instrument forecasts use only prior readings. A prediction with a hydraulic input has later boundary information and is conditional. Reporting delay, seasonal dependence and shared sensors prevent interpreting the total as independent samples. No unmonitored location acquires skill from a successful meter.

## Reproduction

Use the study guide and pinned inputs. Preserve the case clocks, station exclusions and earlier controls. Recreate intermediate arrays in separate private scratch.

## Record history

- 2026-12-29 · Registered the method and acceptance tests before looking at its results.
- 2026-12-29 · Recorded the results and the decision. No deployed settings changed.

[Evidence and original files](https://tripofisch.com/sturgeon/lab-notebook/salt-memory-delay-20261229.html#evidence) · [Record](https://tripofisch.com/sturgeon/lab-notebook/records/salt-memory-delay-20261229.json)
