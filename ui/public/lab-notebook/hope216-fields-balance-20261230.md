# Can a field store retain water without inventing an outlet?

[Sturgeon lab notebook](https://tripofisch.com/sturgeon/lab-notebook/hope216-fields-balance-20261230.html) · Bay-Delta water pathways · 2026-12-30 · completed

The field calculation conserves water in each supported interval. Pan measurements resolve only a subset of low-stage dates.

## Question

Can recent river head, observed pan evaporation and rainfall bound visible storage on separate agricultural checks?

## Method

Carry the earlier 0.12 m and 0.50 m capacity scales and 3.89 m mapped shelf as explicit sensitivities. Resolve water over land units with uniformly distributed filling thresholds, V per area equal to D times x squared divided by two at occupied fraction x. Compute measured overtopping supply separately from rain, overflow, loss and remaining water. Use a 28 day history ending before the observation and only fully elapsed calendar dates for weather. Use clean local stage observations only. Exclude the current partial day from daily supply estimates. Where available, use its measured level only to determine eligibility.

Take the median of no measurements implicitly. For the primaries require complete stage, rainfall and direct pan evidence after the most recent complete overbank fill. Start from both empty and full. Only activate resolved stores. Preserve a rain-only option, separate temperature-derived evaporation and instant, sealed, linear and square-root drawdown limits. Test closed budget, no repeated river withdrawal, changing surface, time order, area splits, partial coverage and physical upper bounds. Record weather uncertainty and initial sensitivity instead of imputing a missing day.

## Measured

Report fill and withdrawal per unit area and status on every previously opened and pending day, with no new optical labels. Prove the closed balance numerically and with analytic limits. A measured pan rate is a scenario, not a measured on-site evaporative flux.

## Results

At a maximum depth of 0.12 m the full pocket holds 0.06 cubic metres per square metre of potential pond. Tests cover initial uncertainty, repeated overtopping, area subdivision, dry and wet limits, two drawdown laws and an interrupted record.

Nine of thirteen below-shelf dates in the earlier group and nine of 21 below-shelf candidate dates resolved a measured-pan store. The calculated fractions on 13 February and 24 May 2023 were about 0.86 and 0.21.

The first analytic test used exact floating-point equality for a fractional result. Rechecking with numerical tolerance preserved the original equations.

## Physics

Variable wet area matters for loss. The calculation removes a measured depth over the still wet part and separately books rainfall, overflow and head-driven replenishment.

## Prediction

The study uses observed conditions or field sections to test a mechanism. It does not measure an issued forecast or performance against a competitor.

## Decision

Preserve the tested ledger for offline comparison. It is not coupled to the channel, so it cannot debit or add modeled river water.

## Limitations

Prescribed head supplies and rainfall remain separate diagnostic terms. Do not modify river discharge or infer a pump operation. A hydroflattened contour can be wrong. The ending occupancy is a daylight diagnostic without within-day weather.

Missing observations reset the uncertainty interval. A complete fill can resolve that interval again. The printed ledger describes the current supported span and is not a continuous hindcast across gaps.

## Reproduction

Use the Woodland archive and earlier Woodland inputs described in the field guide. Keep raw observations outside the source tree. Pin the input versions and use the listed Python environment.

From the repository root run python -B tools/validation/hope216_fields_20261230/verify216.py STUDY_CACHE EARLIER_ROOT MODERATE_CACHE CHANNEL_CACHE FIELDS_CACHE with network access disabled. The verifier replays the unchanged controls and checks all study results.

## Record history

- 2026-12-30 · Registered 2026-12-30T17:50:35.742139+00:00 before examining new evidence.
- 2026-12-30 · Completed 2026-12-30T18:04:11.916657+00:00. The common offline replay verified the source and results against preserved inputs. No operational change.

[Evidence and original files](https://tripofisch.com/sturgeon/lab-notebook/hope216-fields-balance-20261230.html#evidence) · [Record](https://tripofisch.com/sturgeon/lab-notebook/records/hope216-fields-balance-20261230.json)
