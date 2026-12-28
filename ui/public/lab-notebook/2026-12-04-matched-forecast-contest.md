# The first matched forecast contest

[Sturgeon lab notebook](https://tripofisch.com/sturgeon/lab-notebook/2026-12-04-matched-forecast-contest.html) · Forecast verification · 2026-12-04 · completed

The first prospective snapshot shows useful temperature and some flow performance, but large salinity weaknesses. It is too short to establish fourteen-day skill.

## Question

How does the published model compare with observations, raw source fields and strong simple baselines on matched support?

## Method

Scored a frozen snapshot for Bay–Delta, Rhine–Meuse and Columbia, grouping exact model/region/calibration fingerprints and identical comparison support.

Separated verified publication receipts from older unverified rows, excluded held source tails beyond native support, and retained exact-issue own-solver comparisons.

Historical simple baselines were reconstructed from revised history. Added freezing of actual baseline inputs and coefficients at capture for subsequent issues; never merged the two provenance classes.

## Measured

Station/lead-specific matched errors, source and persistence skill, publication eligibility and elapsed lead. The summarized snapshot uses code fingerprint 45209223a033.

## Results

Bay temperature RMSE: model 0.354°C, raw source 0.925°C, persistence 0.432°C on 194 pairs. Sacramento temperature: 0.173, 0.267 and 0.239°C on 48 pairs.

Bay salinity RMSE: model 2.062 PSU, raw source 7.361, persistence 1.657 on 16 pairs. Delta EC: model 1161.200 µS/cm, persistence 234.056, harmonic-plus-recent-residual 203.313 on 382 pairs.

Delta flow RMSE was 14.618 m³/s versus persistence 68.791 on 80 pairs; Sacramento flow was 15.826 versus 6.635 on 70 pairs.

Longest verified elapsed leads were 17.47 hours for Bay–Delta, 12.37 for Rhine–Meuse and 13.39 for Columbia. None supports a fourteen-day skill claim.

## Physics

This experiment improves the fairness and auditability of verification; it does not itself change the physical model.

## Prediction

Mixed early evidence: temperature and some flow groups improve, while salinity and other river/coast groups lose to simple baselines. No broad superiority or long-range claim is justified.

## Decision

Keep accumulating issued, matched forecasts across independent events and leads. Prioritize salinity initialization/transport and river water budgets.

## Limitations

Repeated station/issue pairs are not independent events. Short and sparse groups cannot support regional rankings.

Historical baseline inputs have revision uncertainty. Contemporary frozen competitors must be scored separately.

Raw source comparison is unavailable for some variables; that absence is not a win.

## Reproduction

Use the frozen cutoff and snapshot/summary commands in tools/validation/matched_contest/README.md. Machine-readable results retain the station groups, masks and fingerprints; receipts bind the full archived reports.

## Record history

- 2026-12-04 · Retrospective notebook write-up from the existing report and retained evidence. The experiment date and any original frozen declarations are separate from this write-up; no new run is claimed.
- 2026-12-05 · Reviewed explicit physics, prediction and decision badges during the publication audit. Removed automatic keyword inference, which could mistake negated gains or retention of a control for candidate success. Original measurements, result prose and evidence are unchanged.

[Evidence and original files](https://tripofisch.com/sturgeon/lab-notebook/2026-12-04-matched-forecast-contest.html#evidence) · [Record](https://tripofisch.com/sturgeon/lab-notebook/records/2026-12-04-matched-forecast-contest.json)
