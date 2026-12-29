# Can independently estimated tidal curves agree on the strength of a tide?

[Sturgeon lab notebook](https://tripofisch.com/sturgeon/lab-notebook/gauge-water-resolution-20261229.html) · Bay-Delta water pathways · 2026-12-29 · completed

Agreement between disjoint earlier tide estimates helps limit local risk but cannot by itself maximize wins.

## Question

A local tide that appears in only one week can be a false signal. Shape agreement over disjoint prior periods could isolate a repeatable fraction.

## Method

Require positive correlation between forecasts fitted on disjoint early and late blocks. Compare separate one-week curves, 14 versus 7 days, and 14 against 14 days. Reduce weight by disagreement in the oscillating part alone, and by the smaller ratio. Include a one-week shutoff and reversal counterexample. No decisions using which station failed.

## Measured

Require at least 90% of the prior week and at least 80% of the scoring window on the nominal 15-minute grid. Keep gaps. Test last reading and prior 25 hours on identical samples. Include date and gauge exclusions, strict unflagged targets, gains of ±3%, ±15 minute clock and leave-one-out sensitivity. Show full duration, first five days, second week and day 14. Require lower average and typical station errors in both seasons and years and no >5% weekly or whole-period harm for a general recommendation. Each method must be sealed before verification. Keep all failures and report absent records.

## Results

Two separate seven-day fits gave 363.0 µS/cm with 95 wins over 142 held readings. Fourteen then seven days gave 368.1 with 100. Two fortnights gave 367.0 with 102.

Using the smaller strength estimate as an additional condition left 368.0 and 103 wins for the two-fortnight version. None of these six rules had a full-interval loss exceeding 5% over holding.

Known phase reversal and shutoff in the last week removed the 14-versus-7 contribution. A pure semidiurnal wave retained over 99.99% of its weight.

## Physics

The normalized overlap penalizes wrong phase and amplitude together. The earlier time origin is shifted when projecting the first block.

## Prediction

The plain variance method won more records. The two-fortnight case still had one excessive loss on day 14.

## Decision

Retain the disjoint comparisons as evidence of coherence. Do not select a replacement by full-period mean alone.

## Limitations

Review the four earlier gauge histories and the six 2026 hydraulic starts separately. Earlier histories were already examined. No issued forecast or independent operational score is established.

CDEC event sensor 100, all 43 codes from the November supplement. Four earlier 14-day starts on 1 April and 1 September 2017 and 2022 at 08 UTC. No reuse of 2025, protected trials or production data. Use 29 preceding days. Timings are Pacific standard time as encoded by this CDEC source. Include a 24-hour data embargo as a separate forecast. Observations are retrievals from a later archive. No guarantee these grades or values were issued in real time. This is a point estimate. No DSM2 or live solver pairing is asserted. The four dates above have already been examined in the earlier gauge tests. In 2026 reuse six examined launches only as a separate development test. Coverage and missing records are retained. Do not pool these scores.

## Reproduction

Use the study guide and pinned inputs. Preserve the case clocks, station exclusions and earlier controls. Recreate intermediate arrays in separate private scratch.

## Record history

- 2026-12-29 · Registered the method and acceptance tests before looking at its results.
- 2026-12-29 · Recorded the results and the decision. No deployed settings changed.

[Evidence and original files](https://tripofisch.com/sturgeon/lab-notebook/gauge-water-resolution-20261229.html#evidence) · [Record](https://tripofisch.com/sturgeon/lab-notebook/records/gauge-water-resolution-20261229.json)
