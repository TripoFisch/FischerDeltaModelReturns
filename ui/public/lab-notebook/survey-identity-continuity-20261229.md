# Why do measured area, speed and discharge sometimes disagree?

[Sturgeon lab notebook](https://tripofisch.com/sturgeon/lab-notebook/survey-identity-continuity-20261229.html) · Field survey identity · 2026-12-29 · completed

Reported precision can account for 36 of the 39 large internal discrepancies between discharge and speed times area.

## Question

The earlier audit found 23 of 27 discrepancies at Yolo Bypass. Can rounding, flow sign, field method or multiple channels explain those discrepancies without treating the instrument as faulty?

## Method

Reconstruct signed flow and magnitude closure from original agency fields. Compare the original 5 and 10 percent flags with a conservative display-precision envelope of plus or minus one half of the least reported digit in each original number, and separate 1, 5 and 10 percent perturbation bounds. Count visits and rows. Group by instrument, method, channel multiplicity, near or far location, flow scale and site. Report uncertainty in original numeric formatting. Never change the readings.

## Measured

A discrepancy is unexplained when the stated interval calculation cannot close it. Do not infer an instrument fault from that alone. No adjusted measurement is a legal operational predictor.

## Results

The original 1,978 positive complete records reproduce 27 discrepancies above 5% and nine above 10%. Decimal subtraction corrected a preliminary floating-point boundary error at exactly 10%.

All 2,038 signed triples yield 39 discrepancies above 5% over 32 visits. Only three could not close at displayed precision, one each at 11335000, 11421000 and 11453000. At Yolo Bypass, 26 of 27 could close.

## Physics

The published digits allow overlap in many cases. Format, measurement alignment and actual instrument uncertainty remain distinct. These results cannot diagnose a faulty gauge.

## Prediction

This checks consistency of quantities in each agency row. There is no prediction or adjustment of those observations.

## Decision

Keep every reading and treat the three remaining discrepancies as unresolved checks. Do not infer hardware failures.

## Limitations

Sturgeon 2.1.3 research using the existing 2017–24 field-channel archive only. All of these dates were already used in prior channel-shape experiments. They are development and diagnostic evidence, even with a chronological fit. No new requests, 2025 rows, protected evaluations, production edits or forecast claims. The field visit time is separate from archive revision or publication time. Later location or channel metadata may describe an outcome but must not enter a predictive estimate.

The numerical tests are isolated research only. No production change. Shape comparisons condition on observed discharge and cannot measure an issued forecast.

## Reproduction

Use an isolated workspace and restore the separately archived 2017–24 survey responses. Follow the offline instructions, then run python -B verify_identity.py all with the separate acquisition cache. Without that cache the source links, results and original public-file checksums remain available.

## Record history

- 2026-12-29 · Registered the comparison before evaluation.
- 2026-12-29 · Completed the registered checks and saved the comparisons and research decision. No operational change.

[Evidence and original files](https://tripofisch.com/sturgeon/lab-notebook/survey-identity-continuity-20261229.html#evidence) · [Record](https://tripofisch.com/sturgeon/lab-notebook/records/survey-identity-continuity-20261229.json)
