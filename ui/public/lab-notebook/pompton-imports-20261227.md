# Do the Pompton checks depend on test order?

[Sturgeon lab notebook](https://tripofisch.com/sturgeon/lab-notebook/pompton-imports-20261227.html) · Whole-system quality assessment · 2026-12-27 · completed

A shared helper directory disappeared when Pompton ran immediately before the flow checks. All five orders now pass.

## Question

Why did the staged regression report five setup errors after the same checks passed in the larger suite?

## Method

Repeat both orders in isolation. Check each published replay independently. Compare an explicit test import path to the original fixture without altering any model results.

## Measured

Pass and failure counts by order, standalone commands and agreement with all archived results.

## Results

A shared helper directory disappeared when Pompton ran immediately before the flow checks. All five orders now pass.

Before the fix the affected order passed two tests then had five setup errors. Reversing it passed seven. The repair passes all seven either way.

Three standalone replay commands matched the archived results and left all six JSON files unchanged.

## Physics

A Python test fixture supplies the required directory only during the flow tests.

## Prediction

No forecast calculation or result changed.

## Decision

Keep the scoped fixture. Preserve the original tests and research scripts.

## Limitations

The experiment tests these three modules and published commands. Other test interactions are outside scope.

## Reproduction

Use the attached field report for commands, revision, data requirements and cutoffs. Check the archived summaries offline. Full extraction requires the original files. Later retrievals can differ.

## Record history

- 2026-12-27 · 27 December 2026 UTC. Question and comparison registered before reviewing the reproduction checks.
- 2026-12-27 · Results checked on 27 December UTC. Keep the scoped fixture. Preserve the original tests and research scripts.

[Evidence and original files](https://tripofisch.com/sturgeon/lab-notebook/pompton-imports-20261227.html#evidence) · [Record](https://tripofisch.com/sturgeon/lab-notebook/records/pompton-imports-20261227.json)
