# Two imports removed, six calculations reproduced

On December 27, 2026, the [repository check](https://github.com/TripoFisch/FischerDeltaModelReturns/actions/runs/52106210001/job/161118456582)
flagged two unused imports. The [maintenance plan](protocol.md) kept
station data, reporting delays, lead times and model parameters fixed.

The Columbia reader no longer imports json. The New York reader no
longer imports Counter. The [original Columbia file](paired_sources.py.txt)
and [original New York file](thermometers.py.txt) keep the bytes that
were published at `68beb78f869f153742be27a519d3bf39f9c14b03`.

The four [Columbia calculations](../upstream_heat_20261227/README.md)
reproduced their original observation screens, two-week forecasts,
NOAA comparison and daily Chinook temperature categories. The two
[New York calculations](../harbor_heat_20261227/README.md) reproduced
their daily overlaps and 14-day temperature results. The raw station
and forecast files were checked against the original receipts. Both
sets of results were identical. Keep the import repairs. The earlier
model decisions stand.

Run the six commands in the linked reports with the original capture
directories to check raw extraction, or omit the directories to use
the frozen inputs. From the repository Python directory also run
`python -m ruff check --no-cache --select F,E9 . ../tools`.
