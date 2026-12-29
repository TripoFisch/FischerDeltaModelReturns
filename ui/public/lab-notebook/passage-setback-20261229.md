# Can a launch one metre from the edge be assumed to transfer in the first call?

[Sturgeon lab notebook](https://tripofisch.com/sturgeon/lab-notebook/passage-setback-20261229.html) · Bay and coastal interfaces · 2026-12-29 · completed

One of six approach times exceeded 15 seconds because the entrance cross-sections were unequal.

## Question

Does the initial travel time ever exceed the shortest sampling interval just from the real aperture depths?

## Method

The first Rust build rejected an exponent syntax. After a literal-only correction the first route stopped at an overly strict preflight assumption that all approach times would be less than 15 seconds. No complete trial result was emitted. The original geometry has an area ratio above four at channel 442. Keep the release, section areas, speeds, exchange clocks and physical route unchanged.

Replace this single input preflight with the test that the approach occurs before the imposed reversal starts at 300 seconds. Use both the direct setback-over-speed and an independent ray-to-line crossing. Report cases spanning more than one scheduled sample and retain the original plus one internal step timing screen in every case. Check whether a coarse clock changes the order of the two interfaces.

## Measured

Require independent first-contact times within 10⁻⁶ seconds of the setback calculation and mass/route preservation under the original test rules. Do not rescale current or move launches to force a first-step crossing.

## Results

The initial Rust build stopped at an exponent typo. A literal-only correction exposed an independent preflight assumption that all first approaches take less than 15 seconds.

Keeping the geometry fixed, channel 442’s wider entrance moves at 0.059 m/s under the matched-volume test. The 0.917 m setback takes 15.531 seconds. All six approaches take 1.267 to 15.531 seconds.

An independent ray intersection reproduced the setback-over-speed times to better than 0.000001 second. All crossings precede the start of the current reversal at 300 seconds.

## Physics

With equal volume transport the wider endpoint can have much lower speed. A nominal one-metre offset has no common travel time.

## Prediction

No current observation informed the prescribed speeds.

## Decision

Use the actual ray travel time and retain the original route and delay tests. Preserve the failed source as well as the two isolated preflight fixes.

## Limitations

A constant normal velocity between release and coast is a controlled clock test, not a calibration of mouth current direction.

A physical model test cannot authorize an operational change. No deployment.

## Reproduction

Run quickcheck.py for the compact numerical audit, then use the linked replay guide for the complete computation. The input index distinguishes historical publications, station files and code identities.

## Record history

- 2026-12-29 · Registered hypotheses, calendar and acceptance rules before the calculation.
- 2026-12-29 · Use the actual ray travel time and retain the original route and delay tests. Preserve the failed source as well as the two isolated preflight fixes.

[Evidence and original files](https://tripofisch.com/sturgeon/lab-notebook/passage-setback-20261229.html#evidence) · [Record](https://tripofisch.com/sturgeon/lab-notebook/records/passage-setback-20261229.json)
