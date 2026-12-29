# How much salt skill survives a reporting delay?

[Sturgeon lab notebook](https://tripofisch.com/sturgeon/lab-notebook/tide-supply-lag-20261229.html) · Bay and coastal interfaces · 2026-12-29 · completed

The lower-probe trend survived one missing hour. With six hours or a day missing it lost one of six comparisons against equally delayed astronomy.

## Question

Can the slowly changing supply be separated from tidal salt changes without knowing the last readings immediately?

## Method

Withhold zero, one, six and 24 hours of every local current and both conductance records before launch. Refit the full astronomical stress basis on remaining support. Preserve the same valid verification clock at every delay. Do not see intervening observations. Check the zero delay implementation against the earlier single-clock, slope and agreed responses. Retain the last available reading at each delay for a matched hold.

Test the earlier seven-day saturating trend alongside its two components, an agreement shift and a decaying derivative. Add a two-time-constant alternative carrying the residual unsupported by the long trend for one local lunar day only. Also use just the signed change of the two previous seven-day means extrapolated with a seven-day decay. Do not select by date, site or error.

Apply the corrections independently to both salt sensors and compare their resulting signed difference. Compare current RMS, opposing directions and common reversal accuracy at each delay with the original seven frequencies as the common reference.

## Measured

Compare supported station cases by target. To qualify as robust require improvement against local stress at every case under every delay, and no further deterioration of the held signed separation relative to the preceding method.

## Results

At zero, one, six and 24 hours simulated delay the trend gave 1,722, 1,736, 1,817 and 1,903 µS/cm. It beat the equivalent delayed harmonic control in six, six, five and five of the six cases.

At a full day of delay, retaining an unsupported closing residual for one tide yielded 1,888, while a slope from consecutive weekly means gave 1,975. Each failed one lower comparison.

The initial experiment stopped on a missing midpoint output key. The repaired run omitted that unrequested midpoint and reproduced the no-delay controls before scoring.

## Physics

A lower-frequency trend can bridge small reporting interruptions. Its endpoint estimate becomes less reliable when the last tide is missing.

## Prediction

The no-regression rule failed. Simulated publication delays alone cannot establish actual forecast reliability.

## Decision

Retain the trend for external testing only.

## Limitations

Delays are sensitivity tests. They cannot establish actual historical publication dates. Seven days is a design choice, with only two fortnights per replay.

A station hindcast cannot authorize an operational change. No deployment.

## Reproduction

Run quickcheck.py for the compact numerical audit, then use the linked replay guide for the complete computation. The input index records public sources and quality constraints. The guide distinguishes the commands that use public evidence alone.

## Record history

- 2026-12-29 · Registered hypotheses, calendar and acceptance rules before the calculation.
- 2026-12-29 · Retain the trend for external testing only.

[Evidence and original files](https://tripofisch.com/sturgeon/lab-notebook/tide-supply-lag-20261229.html#evidence) · [Record](https://tripofisch.com/sturgeon/lab-notebook/records/tide-supply-lag-20261229.json)
