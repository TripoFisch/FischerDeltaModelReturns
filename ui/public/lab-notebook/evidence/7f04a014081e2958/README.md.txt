# The two ends of Second Mallard

Two experiments registered December 28, 2026 UTC. Each of the four repeated [marsh starts](../bay_marsh_restart_20261228/README.md) preserved the earlier station arrays, source terms, initial state, water, held comparisons and full conductivity budget exactly. Here we measured what actually moved through the channel ends at every substep. Positive supply uses the mixed node value. Export uses the outgoing concentration at the face. Count water each time it crosses. The same water may return.

## The single reserve start

| Issue and reach | Endpoint | In, million m³ | Out, million m³ | Conductivity in, µS/cm | Out, µS/cm |
| --- | --- | ---: | ---: | ---: | ---: |
| Nov 2 First | 373 | 4.092 | 5.417 | 12,963 | 12,628 |
| Nov 2 First | 398 | 3.914 | 2.598 | 12,165 | 12,463 |
| Nov 2 Second | 398 | 0.495 | 1.851 | 12,574 | 12,046 |
| Nov 2 Second | 399 | 3.184 | 1.845 | 11,886 | 11,878 |
| Nov 19 First | 373 | 3.955 | 6.583 | 9,985 | 9,357 |
| Nov 19 First | 398 | 5.046 | 2.397 | 8,838 | 9,392 |
| Nov 19 Second | 398 | 0.630 | 3.221 | 9,399 | 8,764 |
| Nov 19 Second | 399 | 4.340 | 1.711 | 8,416 | 8,575 |

Both directions occurred in every band. Node 399 supplied about 87% of inbound volume on Second Mallard. This end was the fresher supply over each complete window. The first 48 hours of the November 19 storm reversed the contrast. Water from 399 averaged 2,285 µS/cm higher than from 398. During that band supply from 398 was small at 72,133 m³. The modeled salinity RMS error there was 2.587 PSU versus 0.383 for holding.

The maximum absolute substep-integrated EC-volume accounting residual across bands and channels was below 7 × 10⁻¹⁶ of the inventory or throughput scale. The separate water-volume check was less exact at Second Mallard. The worst band there reached **3.57 parts per million** and the first full window reached 1.29. The local water check therefore misses a one-part-per-million requirement. Treat these as diagnostics only. The two runs used identical water. No conductivity-volume quantity here is a mass in kilograms.

## A change at Second goes out toward First

Setting a different initial value in channel 490 reduced conductivity times volume there by 265 million and 364 million µS/cm·m³. In the early November run the absolute difference fell below half in 5 h 20 min and below 10% in 23 h 30 min. On November 19 these times were 11 h 10 min and 28 hours, with a brief recovery to 10.26%. Only the first passed the single lunar day rule. After 48 hours neither exceeded 2.06% in channel 490. The largest differences transmitted to channel 489 reached 16.8% and 19.9% of the starting change in 490.

The net difference exported at node 398 accounted for almost the entire initial contrast. The two signed flux totals at 399 largely canceled. The independent differential budgets agreed within 5 × 10⁻¹⁴ of the initial change. The correction on 490 alone is short-lived. Check whether the inflow from 491 needs a different starting gradient.

## Reproduction

Use Sturgeon 2.1.2 base `511623e1969e0cfd3aa880995c5d1310c82f4379` with the previous studies. Run `PYTHONPATH=python python -B tools/validation/bay_marsh_flux_20261228/verify.py` and `python -B -m pytest -q tools/validation/bay_marsh_flux_20261228/test_flux.py`. For raw samples use `track.py ARCHIVE CASE MODE` with nov02 and nov19 and the reserve and double modes from the previous field report. Each of the two input packages passed all 53 checks before and after. The four runs took 248 seconds at 4,791,910,400 bytes peak. Both machines reproduced the results and the guest passed 157 checks. The first replay uses observed future boundaries. The second has a shortened last day. No confirmed operational receipt clock or matching DSM2 score is available.
