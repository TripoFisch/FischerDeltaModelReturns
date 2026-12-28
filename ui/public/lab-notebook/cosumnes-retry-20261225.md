# Can a failed carried Cosumnes reach be retried safely?

[Sturgeon lab notebook](https://tripofisch.com/sturgeon/lab-notebook/cosumnes-retry-20261225.html) · Coupling and restart · 2026-12-25 · completed

A failed carried reach can restart at DSM2 node 446 over the full 21 days. The failed attempt is kept in the shadow report. A different failure still stops the run.

## Question

Does the retry preserve an explicit record of the lost routing?

## Method

Inspect the dry-section retry at f5f1d9a3. Limit it to an explicitly carried river and restart the complete comparison.

## Measured

See the measured quantities, checks and units in the result and attached evidence.

## Results

A failed carried reach can restart at DSM2 node 446 over the full 21 days. The failed attempt is kept in the shadow report. A different failure still stops the run.

## Physics

This check isolates the stated mechanism or implementation. Other processes are held outside its scope.

## Prediction

No independent forecast skill is inferred.

## Decision

Retain the bounded retry with its distinct label.

## Limitations

The retry lacks the added travel time and floodplain response. The original description of the default refers to December 25.

## Reproduction

Use the linked report and checks for the specified revision. The retained source is an audit trail. Exact input files and the original browser session may be unavailable.

## Record history

- 2026-12-27 · Retrospective write-up on 27 December 2026 from preserved reports and evidence. The study date identifies the original review. This page was added later and is not evidence of advance registration.

[Evidence and original files](https://tripofisch.com/sturgeon/lab-notebook/cosumnes-retry-20261225.html#evidence) · [Record](https://tripofisch.com/sturgeon/lab-notebook/records/cosumnes-retry-20261225.json)
