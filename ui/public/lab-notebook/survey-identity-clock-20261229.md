# Can a historical reconstruction accidentally combine channels from different times?

[Sturgeon lab notebook](https://tripofisch.com/sturgeon/lab-notebook/survey-identity-clock-20261229.html) · Field survey identity · 2026-12-29 · completed

A visit can span five hours. Even a one-minute window can merge several measurements.

## Question

A field crew can collect several readings in one visit. Is an averaging window or a field visit a defensible unit for a time-dependent flow?

## Method

Measure time span and sign changes at one visit and one measurement number. Count observations sharing a timestamp across visits, and visits crossing UTC day, month or annual cutoffs. Stress 1, 5, 15, 60 and 120 minute partitions. Separate Freeport, Yolo Bypass and Wheatland. Contrast a proposed identity that keeps every feature ID with an order-agnostic multiset of measurement metadata, in original and reversed response order.

## Measured

Require identical full input recovery under reversal. Never use a later row before its observation time. Report excluded spanning visits at cutoffs and avoid assuming time coincidence alone means either repetition or parallel flow.

## Results

Of 195 visits with multiple rows, 176 span different times, with a median of 42.27 minutes and maximum of 302.15 minutes among those 176. Two visits include both flow signs. Four cross a UTC day and none cross an annual fit cutoff.

One-minute groups merge distinct measurements nine times and distinct visits eight times. Sixty-minute groups merge measurements 142 times. Both identity fingerprints survive reverse ingestion.

## Physics

Several readings in one visit can resolve a varying tide or river. Treating the full visit as one moment loses temporal structure.

## Prediction

The event and visit times constrain later scoring but give no direct forecast measure.

## Decision

Retain the exact time and measurement number alongside the visit. Reject arbitrary coalescing windows for time-dependent flow.

## Limitations

Sturgeon 2.1.3 research using the existing 2017–24 field-channel archive only. All of these dates were already used in prior channel-shape experiments. They are development and diagnostic evidence, even with a chronological fit. No new requests, 2025 rows, protected evaluations, production edits or forecast claims. The field visit time is separate from archive revision or publication time. Later location or channel metadata may describe an outcome but must not enter a predictive estimate.

The numerical tests are isolated research only. No production change. Shape comparisons condition on observed discharge and cannot measure an issued forecast.

## Reproduction

Use an isolated workspace and restore the separately archived 2017–24 survey responses. Follow the offline instructions, then run python -B verify_identity.py all with the separate acquisition cache. Without that cache the source links, results and original public-file checksums remain available.

## Record history

- 2026-12-29 · Registered the comparison before evaluation.
- 2026-12-29 · Completed the registered checks and saved the comparisons and research decision. No operational change.

[Evidence and original files](https://tripofisch.com/sturgeon/lab-notebook/survey-identity-clock-20261229.html#evidence) · [Record](https://tripofisch.com/sturgeon/lab-notebook/records/survey-identity-clock-20261229.json)
