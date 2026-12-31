# Does a later or sharper tide help Grant Line Canal and Rio Vista?

[Sturgeon lab notebook](https://tripofisch.com/sturgeon/lab-notebook/delta-tidal-shape-20261231.html) · Forecast verification · 2026-12-31 · completed

A 30-minute delay helped Grant Line Canal. Splitting the signal across faster and slower paths helped Rio Vista. Neither change improved both sites enough for a shared rule.

## Question

Can changes in travel time, lateral exchange or the sharpness of the salt front explain the within-day conductivity misses at these sites?

## Method

Use the predicted tide available at publication. Change the timing, spread arrivals across paths, allow storage, or sharpen the front. Also test the opposite phase. Keep each forecast day’s arithmetic mean unchanged.

Match the original 67,679 forecast pairs first. Score all 56,418 salt pairs, with 23 conductivity and two salinity records. Check the first two days separately and preserve the issued forecasts after that.

Fewer than 24 hourly predictions remained for the second day in every case. The main test therefore kept that day unchanged. A separate protocol, registered before measuring forecast gains, used the most recent 24 forecast points ending on day two.

## Measured

Root mean square error, changing part of the error within each lead day, support, wins against DSM2 and holding steady, and sensitivity to dropping a publication date. Each of the two target stations had 24 starts across 14 dates.

## Results

On day one at Grant Line the half-hour delay reduced error from 115.79 to 113.96 µS/cm. DSM2 missed by 115.12. On day two the partial-clock test gave 108.93 against 111.49 as issued and 110.56 for DSM2.

At Rio Vista the split paths reduced first-day error from 113.44 to 107.87 µS/cm against 111.22 for DSM2. On day two the result was 115.99 against 122.49 as issued and 120.12 for DSM2. On the smaller first-day subset with a confirmed starting reading, holding that reading missed by 39.53 and split paths by 114.52.

Across the 23 conductivity records, the storage response raised first-day wins against DSM2 from seven to 16. The average station error fell from 397.19 to 392.48 µS/cm but the median rose from 49.88 to 49.94. Storage hurt Grant Line. The reverse shift and sharper front raised the network average.

Across the full fortnight the delay at Grant Line still missed by 121.18 against 120.94 for DSM2. Split paths at Rio Vista missed by 138.28 against 138.13. No candidate passed both sites and network checks.

## Physics

Flow timing provides a testable scale for a concentration delay. A broad section may mix water from several paths. The observed differences do not establish which mechanism caused them.

## Prediction

Two changes beat DSM2 on both early days at different stations. Applying either change everywhere failed the paired screen. Holding the last conductivity reading remains much better at Rio Vista on its matched conductivity sample.

## Decision

Keep the original forecasts. Test a rule based on surveyed channel width and depth on a later set of launches, without assigning separate constants to these sites.

## Limitations

At each focus site, 576 first-day comparisons reuse 328 measured times. The starts overlap. A single forecast day cannot separate neighboring tidal frequencies. The calculations change the predicted value at a sensor and do not demonstrate a conservative hydraulic correction.

## Reproduction

Use the archived delta-halfday-20261231 store at the December 31 midnight UTC cutoff and commands in README.md. Seven physics and clock checks passed. Both reports reproduced all 420 original station and lead-day controls.

## Record history

- 2026-12-31 · 09:42 UTC · Recorded the protocol before testing. SHA-256 d3864c25c175becdc31eaf2cbf3e2bf6d1f066bcfca4565a00d4ebc6ee0473fd.
- 2026-12-31 · 09:45 UTC · After checking support and before comparing the alternatives, recorded the separate trailing-clock test. SHA-256 c9eeb061733c8bd5cee71034840d4f509eac4d28a8440644b6dac1944e92471d.
- 2026-12-31 · Keep the original forecasts. Test a rule based on surveyed channel width and depth on a later set of launches, without assigning separate constants to these sites.

[Evidence and original files](https://tripofisch.com/sturgeon/lab-notebook/delta-tidal-shape-20261231.html#evidence) · [Record](https://tripofisch.com/sturgeon/lab-notebook/records/delta-tidal-shape-20261231.json)
