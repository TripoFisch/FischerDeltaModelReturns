# Six weather-fed rivers were supplying zero water

**Retain the Golden Horn repair. Hold the five Venice inlets.** A
weather calculation already supplied discharge for all six rivers.
The tidal networks asked for rain instead. The empty rainfall series
and a different spelling of the base flow setting left the tidal
solver with zero freshwater from these sites.

Istanbul passed a separate end-to-end check. Restoring the rivers in
Venice changed when flood barriers moved. Checking the real operations
revealed that the simulated barriers already tended to reopen too soon.
A second control rule reduced rapid repeats but made some duration
errors worse. Both Venice changes remain experimental.

## What the public files showed

The [audit protocol](protocol.md) covered all nine regions. The
[archive inventory](inventory.json) records the exact area, cycle,
file hashes, field sampling times, water sources, qualifiers and
capture times. On 27 December 2026 the 09:00 UTC Venice and Bosporus
issues each contained 96 quarter hours leading up to issue and 192
after. The six affected nodes were exactly zero at every forward time.
The adapter's routed forecasts existed at the same sites in a separate
10:08:26 UTC snapshot. It would be incorrect to assign that later
snapshot to the earlier publication.

| Region and junction | Published forward flow | Median routed flow available later for the same window |
| --- | ---: | ---: |
| Golden Horn at Eyüpsultan | 0 | 3.22 m³/s |
| Venice, Palude di Cona | 0 | 8.5 m³/s |
| Venice, Silone | 0 | 6.0 m³/s |
| Venice, Osellino | 0 | 5.5 m³/s |
| Venice, Fusina | 0 | 6.5 m³/s |
| Venice, Canale dei Cuori | 0 | 3.0 m³/s |

The [fetch planner](../../../python/fdmr_runner/fetch.py) uses the
[weather adapter](../../../python/fdmr_adapters/ispra.py) to convert
hourly Open-Meteo rain to runoff using the regional catchment and
retention model. The historical discharge here is modelled too.
The [network](../../../python/fdmr_plugins/open_network/__init__.py)
previously tried to calculate runoff again from a precipitation
series absent at these sites. It read `base_m3_s` where the
[original tables](original.json) specified `baseflow_m3_s`.
The Cuori tidal table said 5.5 m³/s. The existing weather calculation
uses 3.0 m³/s. This discrepancy remains relevant in Venice.

The same spelling mismatch appears on two Rhine–Meuse tributaries,
Dalfsen and Meppel. Their 09:15 UTC publication reports zero base
flow. The decoded inflows fluctuate within about 0.011 m³/s of zero
because they share a compact file with large flows. The referenced
Westervoort gauge measures the IJssel, a different river. We did not
treat that gauge as local rain or insert its flow at either site.
These two proxy inputs need separate evidence. Five other tidal
networks use no catchment tables. Bay–Delta uses a separate solver.

## Water, tides and salt

The [comparison plan](paired.md) used a single frozen driver snapshot
in both simulations. The [full paired results](paired.json) include
qualifiers and the number of supplied values. Both runs started at 00
UTC on 16 December with seven days to settle. There were 420 quarter
hours from 23 December 00:15 through 27 December 09:00, followed by
192 quarter hours through 29 December 09:00. After the join only
forecast inputs were allowed. The extraction was later than that
join. This is a historical replay and an exercise of the 48-hour
forecast path. It cannot measure how well an issued forecast performed.

All 274 historical hourly values and 48 forecast hours for each of
the six input series carried the adapter's weather-route identifiers.
An independent interpolation and time weighting matched every solver
step within 0.0000001 m³/s. Daily node files stayed inside their
encoding bounds. All sea inputs were identical. No salt limit or
negative-depth check failed.

| Effect of routing | Golden Horn network | Venice network |
| --- | ---: | ---: |
| Added volume over the 105 historical hours | 1.21 million m³ | 11.16 million m³ |
| Added volume in the 48-hour extension | 0.58 million m³ | 5.10 million m³ |
| Largest change at any node after warm-up | 0.016 mm | 2.42 mm |
| Largest channel salinity change in the extension | 1.61 | 7.49 |
| Change in barrier operations during warm-up | No barriers | Extra Chioggia closure |

These salinity changes are differences between two simulations.
Freshwater is a habitat driver. Neither salinity nor catch success was
verified. There was no matched competitor test or last-reading score.

### Independent water-level support

The [coverage check](coverage.json) found no interior gauge series in
the runner. The City of Venice Centro Previsioni e Segnalazioni Maree
describes five-minute measurements in metres above Zero Mareografico
di Punta della Salute, using UTC+1. The published links for
[Punta Salute](https://www.comune.venezia.it/it/content/1-punta-salute-canal-grande),
[Burano](https://www.comune.venezia.it/node/5713) and
[Chioggia Vigo](https://www.comune.venezia.it/it/content/8-chioggia-citt)
returned HTML in place of usable data. We found no matched Marghera
series. No station met the 80% requirement. The three exterior model
boundaries use the same [IOC VE19 radar](https://www.ioc-sealevelmonitoring.org/station.php?code=VE19)
with prescribed time shifts. None can verify the interior model.
The Golden Horn has no named independent tide station in this network.

## Golden Horn decision

In the [separate route test](golden-horn.md) only the Golden Horn
changed. Its [result](golden-horn.json) reproduced the original paired
simulation with the shipped configuration. An earlier record of 313 hourly values from 2 December 23 UTC through 15 December 23 UTC tested a larger
runoff event with synthetic sea levels. The flow reached 36.38 m³/s
and matched all 9,360 two-minute steps. That is a test of input
delivery. There is no independent gauge confirmation of that peak.

When the available forecast stopped at hour 12 the driver used those
12 hours and reported holding the last value for the remaining 36.
Removing the entire forecast yielded a declared 48-hour hold. A
conflicting value at the join could not overwrite the history. The
artificial history records include one deliberately late sample, which
is excluded. Missing history and a four-day gap both failed visibly.

Use the existing discharge once at `halic-head`. The reach assumptions
identify the flow as modelled. The catchment is still defined in
[region.toml](../../../regions/bosporus/region.toml). No additional
water is introduced by the particle handoff. The decision covers
the input connection only and remains subject to deployment checks.

## Venice decision against recorded operations

We kept the failed gate check, including the warm-up where it occurred.
The [trace protocol](barriers.md) and [full 180-second trace of
transitions](barriers.json) show that Chioggia reopened at 06:54 UTC
on 20 December while the simulated Punta Salute level was still
above its 1.05 m closing trigger. With the routed rivers, that trigger
still read 1.0556 m at 06:57 UTC. The barrier closed again after just
one model step. These are simulated times.

The [Venice Lagoon Authority operations register](https://www.autoritalaguna.it/operativita-m-o-s-e/)
lists one morning operation across all inlets on each of 20, 21 and
22 December, numbers 167–169. Its entries give **durations**. Individual gate timestamps
are unavailable. The Authority estimates the hydraulic
effect lasts about 25 minutes less than the recorded operation. We
subtracted that interval. These events helped identify the issue and
are diagnostic evidence only.

| December | Hydraulic minutes estimated from operator log | Simulated minutes at Chioggia, original | With rivers | With rivers and revised rule |
| --- | ---: | ---: | ---: | ---: |
| 20 | 355 | 96 | 156 | 138 |
| 21 | 245 | 120 | 120 | 120 |
| 22 | 213 | 0 | 0 | 0 |

The [reopening experiment](reopening.md) required the closing signal
to clear before reopening. All other thresholds stayed fixed. We
averaged absolute duration errors over the dates and inlets, weighting
the two Lido arrays together as one inlet.

| River inputs | Repeat closures within one hour | Mean absolute error in duration |
| --- | ---: | ---: |
| Original | 8 → 6 | 168.5 → 164.7 minutes |
| Routed | 9 → 6 | 161.7 → 164.5 minutes |

The [retest](reopening.json) failed. With routed water, errors
increased at all three inlets. Both variants missed Malamocco and
Chioggia on 22 December. Requiring a clear trigger alone cannot
reproduce the reported operations. Further decisions need actual
operating notices available before each event, an independent set of
dates and interior measurements. No Venice code or settings changed.

## Reproduction

Run from this folder on the revision introducing this report with
the project's Python packages and native bindings on the import path.
The planning baseline is d69ad29f. The archived inputs are private.
Keep the exact compressed snapshot with SHA-256
`4244441b84e310eae62fbd91882243b2ee7da9ce4946092d28af5de8119c4262`.
The snapshot program is read-only. A new capture cannot recover the
same mutable series. The three public file attempts and store query
are documented separately and are unnecessary to reproduce the
simulation.

```sh
python inventory.py /private/snapshot.json.gz
python paired.py /private/snapshot.json.gz
python golden_horn.py /private/snapshot.json.gz
python barriers.py /private/snapshot.json.gz
python reopening.py /private/snapshot.json.gz
python -m pytest ../../../python/tests/test_network_weather_routes.py
```

Only the final command needs no snapshot. The paired program writes
historical simulated station values beside the private archive. Its
staging folder is temporary. No live publication, operational archive,
prior forecast or protected observation changes during these tests.
