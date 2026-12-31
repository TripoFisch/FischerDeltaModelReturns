# Can we reproduce a river trial after the shared station reader changes?

[Sturgeon lab notebook](https://tripofisch.com/sturgeon/lab-notebook/river-source-integrity-20261231.html) · Forecast verification · 2026-12-31 · completed

All 22 Feather branch inputs and 33 Vernalis inputs matched their registrations on the forecast runner. The later gauge reader was correctly rejected by both studies.

## Question

Do the Feather and Vernalis studies still use the exact inputs registered before their independent forecasts?

## Method

Export the registered revision 4f1bd0c0d79e63fe02743f35cab918ae3843e292 into an isolated temporary directory. Before running the controls, require each source in the original registration to have the recorded SHA-256 digest. Repeat this check with the later observation-only ledger as a negative control. Require the original code to pass and the substituted ledger to fail. Never regenerate or change the registered hashes.

Run the original Feather branch and Vernalis checks from the isolated source with its own Python search path. Compare the source inventory with the private pre-issue checkout used for the scheduled locks. A change to one signature prevents replay until the original is recovered.

## Measured

Exact source matches, rejected substitutions, test status and identity of the observed change.

## Results

The isolated export reproduced both exact source lists and passed all five original timing and receipt tests. Each study rejected a one-byte change to the registered reader.

The scheduled copies matched the original bytes. Substituting the new observation reader in a disposable export changed one file in each registration and was rejected. No numerical forecasts or registrations were overwritten.

## Physics

Neither routing algorithm changed in this test.

## Prediction

These checks concern source identity. Prospective skill remains unmeasured.

## Decision

Use the original revision to reproduce and verify both river trials. Run separate regression tests on the expanded operational gauge reader.

## Limitations

These controls examine method integrity and receipt timing. They do not demonstrate accuracy at future observations.

## Reproduction

In a Git checkout with the registered revision present, run python tools/validation/river_source_integrity_20261231/replay.py with pytest and the model dependencies installed. This runs the original tests in disposable directories. The separate README files explain how to reproduce the full runs.

## Record history

- 2026-12-31 · Recorded the comparison, prior inputs and decision criteria before evaluating outcomes.
- 2026-12-31 · Confirmed both active registrations against the previous commit and tested their refusal of newer code.

[Evidence and original files](https://tripofisch.com/sturgeon/lab-notebook/river-source-integrity-20261231.html#evidence) · [Record](https://tripofisch.com/sturgeon/lab-notebook/records/river-source-integrity-20261231.json)
