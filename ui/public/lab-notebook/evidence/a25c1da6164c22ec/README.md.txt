# Weather availability for two marsh thermometers

Registered December 28, 2026 UTC. The frozen November archive contains enough measured local air temperatures for a historical experiment. It cannot reproduce the actual weather outlooks that would have been available at the 25 daily October 26 to November 19 starts.

We used observations through December 3 at 08 UTC, at least 18 occupied hours per day for fourteen preceding and fourteen later days. The stations are the local Rush Ranch reserve site and the two configured sources for Travis. The air forecast grid cell is MTR 116,114.

| Station | Air records in the historical window | Complete prior periods | Complete later periods | Both | Prior by receipt |
| --- | ---: | ---: | ---: | ---: | ---: |
| SFXC1 | 5,019 | 25 | 25 | 25 | 0 |
| KSUU | 604 | 0 | 0 | 0 | 0 |
| USW00023202 | 6,301 | 6 | 2 | 0 | 0 |

The earliest update among the 197 surviving air forecast records was November 25 at 10:07 UTC. All 25 study starts had already passed. The database stores a single observation table and lacks a separate history of issued weather runs. Retaining actual air readings for a diagnostic can reveal the potential benefit of weather information. Using them as forecasts would leak future information.

Use Sturgeon 2.1.2 base `511623e1969e0cfd3aa880995c5d1310c82f4379` plus earlier local work. From the model directory run `PYTHONPATH=python python -B tools/validation/bay_marsh_air_20261228/verify.py`. To regenerate, use `extract_air.py PATH_TO_NOV19_GAUGES_SQLITE` in empty research scratch. The database was verified before and after and opened read-only. Both machines reproduced coverage. Guest extraction took under one reported second at 23,846,912 bytes peak. The verification and 91 regression tests took five seconds, peak 99,848,192 bytes.
