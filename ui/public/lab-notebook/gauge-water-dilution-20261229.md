# Can a conservative tidal response recover the rarer local failures?

[Sturgeon lab notebook](https://tripofisch.com/sturgeon/lab-notebook/gauge-water-dilution-20261229.html) · Bay-Delta water pathways · 2026-12-29 · completed

Reducing confidence in a noisy tide removed every full-period loss above 5% on the four earlier dates.

## Question

At some sites there is little tide left compared with the other variability. Crediting a marginal tide may give the wrong answer when a river pulse arrives.

## Method

Use two and four times the variance of the residual in the ratio denominator. Also square the original ratio. Hold the terminal reading as anchor and test a direct 28-day fit and its quarter blend. No threshold chosen by a site name. Compare all earlier dates and the separate 2026 archive.

## Measured

Require at least 90% of the prior week and at least 80% of the scoring window on the nominal 15-minute grid. Keep gaps. Test last reading and prior 25 hours on identical samples. Include date and gauge exclusions, strict unflagged targets, gains of ±3%, ±15 minute clock and leave-one-out sensitivity. Show full duration, first five days, second week and day 14. Require lower average and typical station errors in both seasons and years and no >5% weekly or whole-period harm for a general recommendation. Each method must be sealed before verification. Keep all failures and report absent records.

## Results

Doubling residual variance gave 357.0 µS/cm versus 457.2 for holding. Quadrupling it gave 378.6 and squaring the original weight 363.3. Each beat holding on 113 of 142 records.

The less conservative ratio was closer overall at 341.7, with one excessive full loss. On day 14, the fourfold choice reduced 490.45 to 409.5 and beat holding on 117 of 143, with no such losses. The double and square variants had one each.

The new scorer initially repeated the original projection instead of the new weights. That identity was discarded. The transfer also exposed a clipping-order difference, corrected by constraining concentration after applying the weight. Original comparison and synthetic checks were required before scoring.

## Physics

The conservative treatment recognizes that a local periodic fit can explain only part of the water history. It cannot classify the remainder by cause.

## Prediction

The fourfold version still had an excessive first-five-day increase. Other local increases appeared under reporting delays.

## Decision

Keep the twofold and fourfold response as research baselines under extended masks.

## Limitations

Review the four earlier gauge histories and the six 2026 hydraulic starts separately. Earlier histories were already examined. No issued forecast or independent operational score is established.

CDEC event sensor 100, all 43 codes from the November supplement. Four earlier 14-day starts on 1 April and 1 September 2017 and 2022 at 08 UTC. No reuse of 2025, protected trials or production data. Use 29 preceding days. Timings are Pacific standard time as encoded by this CDEC source. Include a 24-hour data embargo as a separate forecast. Observations are retrievals from a later archive. No guarantee these grades or values were issued in real time. This is a point estimate. No DSM2 or live solver pairing is asserted. The four dates above have already been examined in the earlier gauge tests. In 2026 reuse six examined launches only as a separate development test. Coverage and missing records are retained. Do not pool these scores.

## Reproduction

Use the study guide and pinned inputs. Preserve the case clocks, station exclusions and earlier controls. Recreate intermediate arrays in separate private scratch.

## Record history

- 2026-12-29 · Registered the method and acceptance tests before looking at its results.
- 2026-12-29 · Recorded the results and the decision. No deployed settings changed.

[Evidence and original files](https://tripofisch.com/sturgeon/lab-notebook/gauge-water-dilution-20261229.html#evidence) · [Record](https://tripofisch.com/sturgeon/lab-notebook/records/gauge-water-dilution-20261229.json)
