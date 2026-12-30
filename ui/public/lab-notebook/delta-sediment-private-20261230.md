# Do point comparisons stay separate from the published sediment forecast?

[Sturgeon lab notebook](https://tripofisch.com/sturgeon/lab-notebook/delta-sediment-private-20261230.html) · Forecast verification · 2026-12-30 · completed

Station estimates travelled into public cycles in both versions. The public copy now carries the channel field and omits the separate research comparison.

## Question

Can the model retain point comparisons for researchers without including them in public cycles?

## Method

Use generated solver data crossing midnight. Check the existing path, explicitly enabled and disabled paths and the handling of a previous local output.

## Measured

Check filenames, metadata, the modelled point and channel values, quarter-hour alignment and the published files.

## Results

The initial two checks failed. The private solver folder contained a station file, and the public cycle also included it. The first observation is expected under the existing local layout. The second violated the decision to keep the diagnostic private.

Filtering the station file and index kept the original data intact. A further check found the same station status in the separate solver summary. Both the tagged summary and a malformed summary failed the additional controls before that route was addressed.

In both model versions the assembled cycle now omits the side file, its link and the point status. The original solver folders retain all three. The public field bytes, issue time, sediment layer and other budget entries agree with the controls. The private five-step fixture still exports point estimates of 13, 14 and 15 mg/L against means of 2, 4 and 6 mg/L at the three selected quarters.

All 68 focused checks passed across solver publication, alternative versions, cycle writing, comparison summaries and water quality.

## Physics

Station estimates and channel averages describe different parts of the same computed concentration field.

## Prediction

This is a publication check. No forecast skill is evaluated.

## Decision

Retain the narrower filter at cycle assembly. Keep the optional research data in the existing private reach folder. Do not adopt the proposed second write location or alter the channel forecasts.

## Limitations

This controls newly assembled cycles. Keep raw solver folders private. The study did not inspect prior deployed data or change existing archives. The proposed alternative storage location was deferred and its write failure behavior remains untested.

No original measurements enter the fixture. The values compare two ways of reading a model field, with no claim about environmental skill.

## Reproduction

Run python -m pytest from the repository root with the six test files named in the attached test receipt. For the original publication failure, use a disposable checkout of e5bba70e6a377b2476980e8db70cbaa292af2289 with the new test_versions.py controls. The first-test text preserves a separate unadopted location test.

## Record history

- 2026-12-30 · Registered the controls and separation criteria before synthetic checks.
- 2026-12-30 · Both checks exposed publication of a private diagnostic. The broader alternate write location was deferred. Registered the narrower cycle boundary check before testing a remedy.
- 2026-12-30 · After the first boundary checks, registered the separate summary path. Observed both additional failures and then checked the narrowed remedy on generated data. No existing issued cycle was rewritten.

[Evidence and original files](https://tripofisch.com/sturgeon/lab-notebook/delta-sediment-private-20261230.html#evidence) · [Record](https://tripofisch.com/sturgeon/lab-notebook/records/delta-sediment-private-20261230.json)
