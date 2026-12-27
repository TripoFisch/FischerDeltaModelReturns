# Daily errors from real forecasts

Cutoff 27 December 2026, 06:00 UTC. The [first plan](protocol.md) measures
every eligible issue. The [second](fortnight.md) follows the same issues
over 14 days. These are two different samples. Each day is 24 hours from
verified publication. Day 14 covers more than 312 and up to 336 hours.
The observations in the archive can have been corrected since first receipt.
There is no hindsight weather or reanalysis substituted into a forecast.

| Measured series with complete reports | Gauges | UTC starts per gauge | Day 1 error | Day 14 error | Unit |
| --- | ---: | ---: | ---: | ---: | --- |
| Delta conductivity | 23 | 7 | 38.95 | 134.77 | µS/cm |
| Delta salinity | 2 | 7 | 2.54 | 3.08 | PSU |
| Delta flow | 5 | 7 | 32.18 | 20.18 | m³/s |
| Willamette | 1 | 10 | 52.63 | 1,017.42 | m³/s |
| Green | 1 | 2 | 11.71 | 19.43 | m³/s |
| Passaic | 2 | 4 | 2.13 | 122.94 | m³/s |
| Rhine and Meuse branches | 5 | 10 | 29.47 | 117.96 | m³/s |

Each cell gives the median of the station root mean square errors. Read the
numbers within each quantity. At day 14 Sturgeon beat DSM2 at 4 of 5 flow,
1 of 2 salinity and 7 of 23 conductivity stations. The median flow errors
were only 0.03 m³/s apart. Neither a tie nor missing evidence counts as a win.
DSM2 refers to the archived runs here, with shared inputs. This does not
establish the horizon of any other service. The 30-of-31 salt result comes
from a separate historical replay and is not the issued score.

The Mississippi has short flow checks. Humboldt and Venice have only
boundary checks. The Bosporus has nearby coastal proxies. Exclude the
rain-derived ISPRA flow estimates. A first archive pass found them among the
ledger rows. Applying the existing measured-series rule and independently
repeating the extraction gave the same filtered SHA-256 digest
`8a5ebf3f5971c9adee51232767080131f2706d6b17b937e8a89a90be235dfebb`.

## Reproduction

Use the runner Python environment for revision `59105ac4` with its Python
directory on PYTHONPATH. The first command needs the forecast and
observation stores and writes to a new file. It uses read-only database
transactions. Revisions to observations can change a later extraction.

```sh
python tools/validation/forecast_horizons/score.py /srv/fdmr-data/store regions /tmp/issued.json
python -I tools/validation/forecast_horizons/report.py --check
```

The second command verifies the saved [station data](stations.json).
Pass `--website PATH` to check the website copy too. Omit `--check` to
regenerate the tables. The columns list identifies the all-issue values.
The complete rows append the 10th and 90th percentiles of signed error
and a list of [UTC issue second, pair count, model RMSE, comparator RMSE].
Each station's issue list stays fixed through day 14. An issue with
a missing day is excluded across all 14 days. Captured last readings
and DSM2 are matched separately, so the baseline sample may differ.
Forecast errors overlap across starts. Percentiles describe past misses,
without a guarantee of future probability.
