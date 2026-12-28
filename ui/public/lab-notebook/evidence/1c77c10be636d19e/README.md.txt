# When two Freeport thermometers disagree

Two registered checks on December 27, 2026 UTC. Sturgeon 2.1.2 at `511623e1969e0cfd3aa880995c5d1310c82f4379` with earlier local repairs. The warning stays in this research folder. No observation, production setting or issued forecast changed.

## One known disagreement

Use the same [paired thermometer evidence](../bay_freeport_heat_20261227/README.md) for April 1 at 07 UTC through December 3 at 08 UTC in 2026. These are CDEC FPT and USGS 11447650. Sensor independence is unknown. Of 20,539 common timestamps, 1,223 lacked support and 19,251 agreed within 3 °C. The 65 remaining differences were all in the already known July episode.

The warning requires consecutive disagreement in four occupied hourly bins, ending at the latest common sample. The first eleven differences had insufficient sustained evidence. The warning started on July 14 at 23:45 UTC, three hours after the first discrepancy. It stayed on for 54 paired readings and cleared at 13:15 UTC on July 15, the first agreeing observation. Both sources were constant for 30 of those windows. Only CDEC was constant for the other 24. Reversing the feeds gives the same classifications. Perturbing later observations did not change decisions.

## Should the model switch automatically?

We evaluated the eight fixed starts plus six-hour starts with a full day remaining, beginning May 15 at 00 UTC. Of 813 starts, 654 agreed, 155 were unassessed and four had sustained differences, all on July 15. Requiring the saved receipt clock made all 813 unassessable. This comparison uses measurement timestamps. Only at 00 and 12 UTC did the varying-source rule select USGS over CDEC. At 06 and 08 UTC both were flat. The 08 UTC reading started the long July simulation.

Next-day mean absolute error and RMS in °C on common sample times for each row. Each start gets one vote. Days require 18 measured hours. The agreement sensitivity includes only timestamps where the difference stays within 3 °C. The two source panels have different initial coverage.

| Initial reading | Target | Starts | Held | Varying source when eligible |
| --- | --- | ---: | ---: | ---: |
| CDEC | CDEC | 652 | 0.382 / 1.356 | 0.364 / 1.240 |
| CDEC | USGS | 652 | 0.371 / 1.252 | 0.325 / 0.922 |
| CDEC | Mean of agreeing pairs | 647 | 0.321 / 0.929 | 0.298 / 0.703 |
| USGS | CDEC | 677 | 0.332 / 1.059 | Unchanged |
| USGS | USGS | 677 | 0.257 / 0.336 | Unchanged |
| USGS | Mean of agreeing pairs | 672 | 0.260 / 0.338 | Unchanged |

At midnight the alternative worsened error against CDEC from 6.79 to 8.59 °C while improving against USGS from 15.21 to 0.15 °C. The two feeds disagree through much of that target day. Only the noon alternative had 18 hours of agreeing future observations. On the original eight issues all 83 eligible CDEC station-days remained unchanged, with CDEC RMS of 6.30 °C. The rule missed the most consequential start. We needed four separate episodes and found just one. Reject the automatic change. No other forecast was available with matching issue and targets.

## Reproduction

Run `PYTHONPATH=python python -B tools/validation/bay_temperature_pair_20261227/verify.py` and `python -B -m pytest tools/validation/bay_temperature_pair_20261227/test_paired.py` from the model root. Keep the adjacent temperature studies. The score file includes input and code digests, individual fixed days, changed issues, bias and the full disagreement timeline. Both machines reproduced the results. Guest verification with 94 tests including three synthetic sensor tests took 11 seconds and peaked at 103,391,232 bytes.