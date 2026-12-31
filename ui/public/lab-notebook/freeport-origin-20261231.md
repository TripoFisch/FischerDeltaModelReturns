# Which river forecast, if any, explains the repeated Freeport rate?

[Sturgeon lab notebook](https://tripofisch.com/sturgeon/lab-notebook/freeport-origin-20261231.html) · Forecast scoring · 2026-12-31 · completed

A ten-day forecast followed by a hold and the configured moving average reproduces the start of the Freeport plateau. The actual issue cannot be identified. The historical adapter also accepted a delayed forecast and a mislabeled archive in controlled tests.

## Question

Does the existing archive show when incoming guidance ended, or only the constant result used by the model?

## Method

Check only the CNRFC Freeport forecast metadata in the six permitted launch windows. Verify the database against the supplied manifest, isolate issue and receipt times and check for a companion archive. Do not read forecast values.

Pass constructed reports through the pre-change adapter and an in-memory store. Test a timely label, a future label, a delayed local receipt, no label, mismatched inner and outer ZIP labels, a late revision to an earlier observation and a later observation.

Construct a ten-day guidance series with a one-hour gap and a held ending. Apply the historical 25-hour average. Compare its timing to the original instantaneous and transport source settings at Freeport.

## Measured

Retained and timely issue clocks, accepted synthetic cases, excluded revisions, final constant sample count and elapsed duration.

## Results

The first five windows had no matching retained rows. For November 19 the 333 hourly times including the launch contained 327 retained positions from 15 later issue labels. No row was available by the launch. No companion Lower Sacramento forecast ZIP was preserved in the package.

The pre-change adapter accepted both timely positive controls and rejected explicitly future-dated outer labels. It also used an earlier issue tag received five minutes late, an untagged series and an apparently earlier ZIP containing a future label. The synthetic ZIP write time is known only because the fixture sets it.

A sample taken after the cutoff was excluded. A value measured before the cutoff but revised five minutes after it supplied the newer value through the pre-change observation grid. A version-aware snapshot excluded that value. The earlier version could no longer be recovered from the updated row.

The artificial gap held the last setting and resumed when the input returned. At the end, ten days of guidance followed by persistence and smoothing became flat at +252.5 hours. The reconstructed instantaneous input also first stayed constant then. It spanned 319 identical quarter-hour samples over 79.5 elapsed hours. The weighted rate began its final 318 samples one quarter later.

## Physics

Forecast issuance, data retrieval, measurement time and model publication are distinct clocks. A centered average delays the appearance of an exactly flat source after guidance ends. Its timing can imitate a known forecast horizon without identifying who supplied the input.

## Prediction

The synthetic tests identify possible pathways for late information. They do not prove that a particular delayed value was used in a historical forecast. The original November issue remains unknown.

## Decision

Keep the historical archive unchanged. Preserve each original issue and receipt, check that archive labels agree and require both valid-time and availability checks for any claimed as-issued replay.

## Limitations

These checks describe the pre-change adapter only. Genuine availability depends on the actual collection deadline. File copy times alone cannot certify receipt.

A later write can replace a timely older version. Missing issue evidence cannot establish that guidance was unavailable to the original system.

## Reproduction

See reproduction.md for the original adapter hashes and commands. Use free_origin.py without arguments for the frozen evidence, or --synthetic to compare another adapter without reading real series.

## Record history

- 2026-12-31 · Registered the protocol before opening new results.
- 2026-12-31 · Keep the historical archive unchanged. Preserve each original issue and receipt, check that archive labels agree and require both valid-time and availability checks for any claimed as-issued replay.

[Evidence and original files](https://tripofisch.com/sturgeon/lab-notebook/freeport-origin-20261231.html#evidence) · [Record](https://tripofisch.com/sturgeon/lab-notebook/records/freeport-origin-20261231.json)
