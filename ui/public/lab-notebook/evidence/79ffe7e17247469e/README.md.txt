# The slough tide follows different branches

Three studies from December 27, 2026 UTC. Changing where we read the flow within Sutter Slough cannot account for its reversals. Most of the simulated tide travels along 380 and 381. At Steamboat another branch, 382, partially cancels the tide through 385.

## Could it be the gauge location?

The development replay starts at noon UTC on November 19, runs for 332 hours to December 3 at 08 UTC and ends with a partial day. At each observed quarter hour we bounded all Sturgeon samples by the instantaneous flows at every computational section and both time-weighted ends. We then allowed an unrealistically favorable comparison by taking the closest value in that interval to the measured flow. This gives a lower bound on error, unavailable when making a forecast. It covers these sections and time conventions only.

| Gauge | Matches | Original Sturgeon | DSM2 | Last reading | Lower bound | All samples point the wrong way |
| --- | ---: | ---: | ---: | ---: | ---: | ---: |
| Sutter | 1,323 | 52.25 | 52.24 | 21.54 | 51.56 | 28 |
| Steamboat | 1,327 | 53.97 | 53.99 | 94.62 | 51.03 | 199 |

Errors are root mean square discharge in m³/s. The two instantaneous sections in channel 379 gave Sutter flow amplitudes 2.85 and 2.95 times measured. Its original time-weighted midpoint had 29 false reversals. Even the lower bound lost to holding steady in every lead band. At Steamboat the three instantaneous amplitudes ranged from 0.69 to 0.82 of the observed tide. The original simulation beat holding in every band there. The attached scores include each endpoint, the two section counts, and days 1–2, 3–5, 6–10 and 11–14. Historical receipt timing is unverified.

## Follow the oscillation

The percentages measure how much each component contributes in the direction of the fitted 12.4206-hour oscillation at the entrance. A value above 100% means that other terms oppose it. This calculation is a projection of two sine and cosine coefficients after fitting a mean, trend and a 23.9345-hour component at the same time. It describes the modeled signal. It cannot tell us how much water actually used each path.

| Entrance | Junction | Term, oriented out of the junction | First week | Second week | Whole |
| --- | ---: | --- | ---: | ---: | ---: |
| Sutter | 300 | 380 | 142.3% | 147.3% | 146.3% |
| Sutter | 300 | 378 | −40.7% | −45.5% | −44.6% |
| Sutter | 301 | 381 | 153.4% | 159.5% | 158.5% |
| Sutter | 299 | 377 | −33.8% | −37.8% | −37.0% |
| Steamboat | 303 | 384 | 107.7% | 109.6% | 108.5% |
| Steamboat | 304 | 385 | 180.0% | 192.2% | 185.3% |
| Steamboat | 304 | 382 | −58.4% | −64.9% | −61.2% |

Rows at successive junctions describe overlapping paths. Do not add them. For each path we included half the entrance storage, full intervening storage, external withdrawals and drainage, and the residual. For example, at 300 the half-storage term contributed −1.8% and at 301 channel 380 storage contributed −12.2%. The largest terms were also dominant in both weeks in DSM2. No reservoir or boundary interrupted these junctions. Maximum Sturgeon residual RMS was under 0.00203 m³/s with a peak under 0.128. For DSM2 the corresponding limits were 0.00012 and 0.00037. These balances support tracing the path to node 302. They do not justify changing the resistance.

## Reproduction

Use the Sturgeon 2.1.2 environment at `511623e1969e0cfd3aa880995c5d1310c82f4379` with the preceding local work. Run `PYTHONPATH=python python -B tools/validation/bay_slough_prism_20261227/verify.py`. The synthetic check covers a reversed link with storage and lateral inflow. To regenerate, use `capture_prism.py SNAP` on nov19-frozen in an empty bounded research folder with the [original replay](../bay_november_20261227/README.md). All 53 input files matched before and after and the entire solver water digest agreed. The guest took 120 seconds and peaked at 755,625,984 bytes. Both machines verified the scores and the guest ran 116 tests in five seconds at 102,281,216 bytes peak.
