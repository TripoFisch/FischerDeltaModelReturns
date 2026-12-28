# Do reversed channels and shelf crossings receive particles at the correct end?

[Sturgeon lab notebook](https://tripofisch.com/sturgeon/lab-notebook/river-joins-20261225.html) · Coupling and restart · 2026-12-25 · completed

The Dutch network distinguishes three shelf cuts. The Dese joins at the far end of Burano. The Sacramento route terminates at node 330. The Mad River and Mad River Slough have no direct transfer.

## Question

Can particles cross real connected ends without an artificial route across land?

## Method

Review f5f1d9a3, 5e61f383 and a7d7deaf. Trace joins in both directions, check terminal orientation and test the original vertex before registering bends.

## Measured

See the measured quantities, checks and units in the result and attached evidence.

## Results

The Dutch network distinguishes three shelf cuts. The Dese joins at the far end of Burano. The Sacramento route terminates at node 330. The Mad River and Mad River Slough have no direct transfer.

## Physics

This check isolates the stated mechanism or implementation. Other processes are held outside its scope.

## Prediction

No independent forecast skill is inferred.

## Decision

Keep the documented end mappings. Report a missing or ambiguous join as a failure.

## Limitations

Mapped bends leave hydraulic chainage unchanged. A valid particle crossing does not test tidal exchange across the cut.

## Reproduction

Use the linked report and checks for the specified revision. The retained source is an audit trail. Exact input files and the original browser session may be unavailable.

## Record history

- 2026-12-27 · Retrospective write-up on 27 December 2026 from preserved reports and evidence. The study date identifies the original review. This page was added later and is not evidence of advance registration.

[Evidence and original files](https://tripofisch.com/sturgeon/lab-notebook/river-joins-20261225.html#evidence) · [Record](https://tripofisch.com/sturgeon/lab-notebook/records/river-joins-20261225.json)
