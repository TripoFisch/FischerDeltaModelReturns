# How much future conductivity can be predicted from earlier tide cycles alone?

[Sturgeon lab notebook](https://tripofisch.com/sturgeon/lab-notebook/gauge-water-transfer-20261229.html) · Bay-Delta water pathways · 2026-12-29 · completed

Even a gauge-only tide estimate substantially improved on the latest conductivity reading in these earlier years.

## Question

The salt calculations often fail against holding the latest reading. Before adding a correction to any model, determine if a measurement method travels across gauges and seasons.

## Method

Use last, half-tidal median, one and seven lunar day average, direct 25-hour repetition, and a 21-day four-harmonic with the most recent 25-hour average. Compare with the nine-component 28-day quarter blend on the same prior and a separate fitted local mean. No pooled fitting.

## Measured

Require at least 90% of the prior week and at least 80% of the scoring window on the nominal 15-minute grid. Keep gaps. Test last reading and prior 25 hours on identical samples. Include date and gauge exclusions, strict unflagged targets, gains of ±3%, ±15 minute clock and leave-one-out sensitivity. Show full duration, first five days, second week and day 14. Require lower average and typical station errors in both seasons and years and no >5% weekly or whole-period harm for a general recommendation. Each method must be sealed before verification. Keep all failures and report absent records.

## Results

The four starts offered 172 possible station windows and 142 clear full comparisons. Holding the last measurement averaged 457.22 µS/cm. Using a 25-hour mean gave 406.08, four harmonics 319.06, nine harmonics 311.85 and a quarter of the extra detail 315.13.

The nine-frequency treatment won against holding in 96 of 142 and lost by over 5% in 37. It improved the day-14 average from 490.45 to 337.22 but had 40 day-14 losses over 5% among 143.

This test used 36 public instrument downloads. Each lead has its own coverage count. All four dates had lower average error under the four-frequency treatment than holding.

## Physics

The history contains the aggregate tidal response of the reach, including channels the network may omit. A meter cannot supply unobserved flows.

## Prediction

The substantial average reduction does not survive every location. None of these numbers uses a DSM2 prediction.

## Decision

Keep these as instrument-only references. Test weaker credit for the tide where unexplained variance is high.

## Limitations

Four earlier issue dates. These are station-only runs using public observation histories, without an issued DSM2 forecast or transport reconstruction on these dates.

CDEC event sensor 100, all 43 codes from the November supplement. Four earlier 14-day starts on 1 April and 1 September 2017 and 2022 at 08 UTC. No reuse of 2025, protected trials or production data. Use 29 preceding days. Timings are Pacific standard time as encoded by this CDEC source. Include a 24-hour data embargo as a separate forecast. Observations are retrievals from a later archive. No guarantee these grades or values were issued in real time. This is a point estimate. No DSM2 or live solver pairing is asserted.

## Reproduction

Use the study guide and pinned inputs. Preserve the case clocks, station exclusions and earlier controls. Recreate intermediate arrays in separate private scratch.

## Record history

- 2026-12-29 · Registered the method and acceptance tests before looking at its results.
- 2026-12-29 · Recorded the results and the decision. No deployed settings changed.

[Evidence and original files](https://tripofisch.com/sturgeon/lab-notebook/gauge-water-transfer-20261229.html#evidence) · [Record](https://tripofisch.com/sturgeon/lab-notebook/records/gauge-water-transfer-20261229.json)
