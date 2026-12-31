# Does a short tide correction survive the real input window?

[Sturgeon lab notebook](https://tripofisch.com/sturgeon/lab-notebook/watershed-delta-tide-guard-20261231.html) · Long warmup, strict clocks and safe fallback · 2026-12-31 · running

The 120-day startup and clock verification is paused. The earlier seven-day boundary trials do not establish that the correction survives the full production input window.

## Question

Can an opt-in short-delay guard reproduce both the tested boundary and all legacy cases without a new input, call, import requirement or model-specific coefficient?

## Method

Use only the signed six-hour change method from the already registered endpoint comparison. Require an explicit displaced-station opt-in, valid different station identifiers, seven days through the exact measured cutoff, a complete predicted interval and a zero original shift. Reject newly negative delays without one finite and unique known extra future astronomical tick. Reject a nonfinite coefficient or a nonpositive gain. No new provider request and no secondary data source.

Exercise the candidate using the existing 120-day grid startup, original fit and 24-hour join. Run all six 2026 boundary receipts and require full-forecast agreement with the previously frozen paired six-hour changes arm to 0.000001 m. Check exact legacy behavior for every unchanged input, including the initial measured 120 days. No forcing, station or field data are added. Test only the overlap where earlier station data actually exist. No outcome series is needed.

Exercise short positive and negative synthetic phases, gauge-datum shifts, resolved long shifts, stale cutoff, missing or duplicate astronomical neighbors, constant inputs, sub-threshold correlation, opt-out, shared station identity, malformed configuration, partial coverage and sign consistency. Isolate the implementation from production. Preserve the unmodified fit, shift and forecast in every fallback. Require signed timing error below 0.15 minutes on all exposed synthetic cases, no changed prior measurements or control preservation failure and no new mandatory library.

Compare raw gauge support to gridded support. Record if the long 120-day window or a gap filled by the existing code changes eligibility. Do not use future field data to close such a gap. Treat the timing and transport screens independently and never infer increased skill from numerical equivalence.

## Measured

Forecast agreement against frozen prior boundaries, raw observations versus gridded inputs, signed errors and guard preservation.

## Results

Registered against the locked six challenge boundaries before reading their paired hydraulic and transport outcomes. No live input was modified.

No full-startup test result is available. The proposed implementation remains untested, with no evidence of continuity at the actual forecast cutoff.

## Physics

A previously undetected short delay can matter for a turning tide. Missing astronomy or a stale gauge can mimic that delay. Correct only a well-defined, displaced observation pair with real temporal overlap.

## Prediction

Seven days of explicit support should reproduce the paired experiment inside a much longer startup. Invalid metadata, a late or incomplete station, a flat wave, a prior nonzero fit or missing forecast support should leave the existing path unchanged.

## Decision

Retain the existing operational behavior. Complete the full-startup and source-timing checks before considering any application.

## Limitations

Reproducing a prior historical boundary or synthetic case does not validate its hydrodynamic benefit. Delivery by the real issuance cutoff remains a distinct test.

## Reproduction

Read the same historical inputs as the six-issue network experiment. Preserve original source and output hashes. Do not edit an installed model.

## Record history

- 2026-12-31 · Registered the isolated implementation, startup length, exact support, coefficients, synthetic thresholds and evidence requirements before checking application behavior.
- 2026-12-31 · Paused before running the long-input verifier. No result, model change or candidate release is implied.

[Evidence and original files](https://tripofisch.com/sturgeon/lab-notebook/watershed-delta-tide-guard-20261231.html#evidence) · [Record](https://tripofisch.com/sturgeon/lab-notebook/records/watershed-delta-tide-guard-20261231.json)
