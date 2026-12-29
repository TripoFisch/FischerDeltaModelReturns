# Can an analog tide capture the change from neap to spring timing?

[Sturgeon lab notebook](https://tripofisch.com/sturgeon/lab-notebook/gauge-water-regimes-20261229.html) · Bay-Delta water pathways · 2026-12-29 · completed

Finding a similar phase was more useful than replaying a previous spring-neap cycle verbatim.

## Question

At a rotating tide gate the same tidal phase can sample different water on successive tides. Earlier records may reveal when an unsteady analog is unsafe.

## Method

Predict at a lag of one spring-neap cycle (14.7653 days) and one lunar month where history is available. Compare with two-week clock repetition and a weighted match to the phase of the local daily and semidiurnal cycles. Use an independent last-cycle reference level and test fade of the analog departure. Never roll a measured series forward beyond the issue.

## Measured

Require at least 90% of the prior week and at least 80% of the scoring window on the nominal 15-minute grid. Keep gaps. Test last reading and prior 25 hours on identical samples. Include date and gauge exclusions, strict unflagged targets, gains of ±3%, ±15 minute clock and leave-one-out sensitivity. Show full duration, first five days, second week and day 14. Require lower average and typical station errors in both seasons and years and no >5% weekly or whole-period harm for a general recommendation. Each method must be sealed before verification. Keep all failures and report absent records.

## Results

A spring-neap delay gave 554.93 µS/cm and a lunar-month delay 511.95. Exactly fourteen days gave 360.15, and phase similarity gave 360.89 against 457.22 for holding.

The similarity rule beat holding 78 times but worsened 57 records by over 5%. Decaying the previous spring-neap signal still gave 455.51.

Where the full lunar-month lag exceeded available history the forecast used only the earlier daily mean. All repetitions wrapped back before the issue cutoff.

## Physics

Salinity depends on which water arrives and its prior history. Matching the phase of a tide alone can repeat the wrong water.

## Prediction

The 319.06 four-frequency reference outperformed the lag and matching approaches in overall mean.

## Decision

Reject direct repetition. Compare repeatability of the harmonic fit across earlier weeks.

## Limitations

Four earlier issue dates. These are station-only runs using public observation histories, without an issued DSM2 forecast or transport reconstruction on these dates.

CDEC event sensor 100, all 43 codes from the November supplement. Four earlier 14-day starts on 1 April and 1 September 2017 and 2022 at 08 UTC. No reuse of 2025, protected trials or production data. Use 29 preceding days. Timings are Pacific standard time as encoded by this CDEC source. Include a 24-hour data embargo as a separate forecast. Observations are retrievals from a later archive. No guarantee these grades or values were issued in real time. This is a point estimate. No DSM2 or live solver pairing is asserted.

## Reproduction

Use the study guide and pinned inputs. Preserve the case clocks, station exclusions and earlier controls. Recreate intermediate arrays in separate private scratch.

## Record history

- 2026-12-29 · Registered the method and acceptance tests before looking at its results.
- 2026-12-29 · Recorded the results and the decision. No deployed settings changed.

[Evidence and original files](https://tripofisch.com/sturgeon/lab-notebook/gauge-water-regimes-20261229.html#evidence) · [Record](https://tripofisch.com/sturgeon/lab-notebook/records/gauge-water-regimes-20261229.json)
