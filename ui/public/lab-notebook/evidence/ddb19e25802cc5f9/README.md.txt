# Three estuaries were showing almost fresh water at sea

The tidal model reads chloride in milligrams per litre. Three regions
gave it salinity values. For example, a channel filled with Humboldt's
assumed ocean water of 33.4 would appear on the map at 0.06034. A
salinity-based habitat calculation could therefore mistake seawater
for freshwater. No fishing advice or fish observations were scored here.

The correction makes the assumed water enter the network on the right
scale. It does **not** show that the assumed concentrations are accurate
at any particular tide. The original daily file test also failed in two
regions. A separate storage change passed that same test. Retain both
changes together for release checks. No prior forecast was overwritten.

## What was on the map

We traced all nine regions. These are maxima over tidal elements in one
[already issued frame](issued.json) each, captured on 27 December 2026
at 09:46 UTC. They are model outputs. The last column gives the sea
assumption at the high end, which need not reach an interior channel.

| Region | UTC issue | Map maximum | Highest assumed inlet salinity |
| --- | --- | ---: | ---: |
| Bosporus | 09:00 | 0.031795 | 38.5 |
| Humboldt Bay | 08:45 | 0.060333 | 33.4 |
| Mississippi–Atchafalaya | 08:15, revision 2 | 0.001862 | 34 |

Puget Sound and Venice used chloride concentrations. Rhine–Meuse used
station chloride at the sea and fixed chloride upstream. Columbia and
New York had no tidal salinity field. San Francisco Bay–Delta uses
another path. Those six did not change. The [audit](audit.json) includes
all the input roles and the [original tables](original.json) record
the revision and full file hashes.

## Why these units

* The [Bosporus regional definition](../../../regions/bosporus/region.toml),
  [two-layer prototype](../../../regions/bosporus/bosporus_2layer.toml)
  and [2.0.0 report](../../../docs/release-2.0.0.md) specify 17.6 and
  38.5 as salinities. This repair leaves the prototype untouched.
* The [Humboldt Bay Harbor District report](https://humboldtbay.org/sites/humboldtbay.org/files/HB_Invasive_Spartina_Eradication_FEIR_0.pdf#page=107)
  puts the long-term entrance average near 33 parts per thousand. The
  [county report](https://humboldtgov.org/DocumentCenter/View/102330/Appendix-P---Tenera-Final-Report-PDF#page=18)
  gives about 33.6 under low freshwater inflow.
* The [Gulf assessment](https://repository.library.noaa.gov/view/noaa/19627/noaa_19627_DS1.pdf#page=49)
  describes 29–32 parts per thousand along the coast during lower
  freshwater inflow and around 36 offshore. River plumes can be much
  fresher. [Lake Borgne](https://repository.library.noaa.gov/view/noaa/4859/noaa_4859_DS1.pdf#page=13)
  has brackish water. The nominal river value of 0.05 converts to
  27.68 mg/L of chloride on the model's scale. The middle 80% of
  [68 USGS measurements at Baton Rouge](https://pubs.usgs.gov/fs/2009/3063/pdf/Ascension_FS.pdf#page=5)
  spanned 15.8–29.4 mg/L, with a median of 23.2.

This evidence identifies the scale. It cannot verify the precise values,
local chemistry or season. The three networks arrived together in
e0c60849. The original ocean values persisted. The full source sets
changed in Humboldt and Louisiana as the Mad Slough and Morganza
connections changed. We interpret the river and brackish values on the
same scale as their regional sea inputs, an assumption that still needs
measurements. No individual salt value was fitted to the replay.

## What changed

Use `salinity_psu` or `chloride_mg_l` in each fixed input. An observed
station still supplies chloride. The legacy `value` always means chloride,
even at small values. There is no numerical cutoff for guessing a unit.
The new parser converts salinity to equivalent chloride once, using
1000 / 1.80655, about 553.54. The existing inverse relationship treats
one litre as one kilogram. Density and ionic composition limit this
approximation, especially in fresh water. It preserves the model’s
chosen salinity scale. Freshwater chemistry remains uncertain.

The [source check](conversion.json) returned all 14 inputs to their
assumed salinity on both inlet paths and in initial water to within
0.0000000001. The chloride fixture stayed at 200 and 500 mg/L.
The seawater control at 19,374 mg/L produced 35.0000997.

## Paired test on historical water levels and flows

The [driver receipt and first result](replay.json) cover 19,520 archived
driver records, including warm-up and lead-in, captured at 09:56:01 UTC
on 27 December. The last driver time was 26 December at 00 UTC. Revisions
can postdate their target. We used NOAA water levels, USGS discharge and
the configured marine model levels for the Bosporus. The optional Golden
Horn rain series was empty, leaving **zero runoff** in both runs.
The catchment specifies 3.2 m³/s under another key. This needs a separate
water-input investigation. No change to flow was allowed here.

After seven days starting at 00 UTC on 17 December, we compared all 192
quarter hours from 00:15 on 24 December through 00:00 on 26 December.
The historical run fixes the start, bypassing live store start selection,
publication links and station checks. It uses the normal driver gap
rules, simulation, time interpolation, channel geometry, daily writer
and mixing diagnostic. The coverage is 7,104 channel values, 960 pool
values and 192 additional gate values in the files. Model medians here
weight each channel and time equally. They do not estimate whole-bay
concentration or use the issued frames above as truth.

| Network | Channels / pools | Previous median | Corrected median | Corrected channel range |
| --- | ---: | ---: | ---: | ---: |
| Bosporus | 9 / 1 | 0.031793 | 17.5985 | 0.2001–17.6000 |
| Humboldt Bay | 11 / 2 | 0.038880 | 21.5215 | 7.5529–33.4000 |
| Mississippi–Atchafalaya | 17 / 2 | 0.0000903 | 0.0500 | 0.0500–9.4298 |

The two computations gave identical levels, flows, areas, depths and
geometry. All channel and pool salinities stayed within their bounds
and the largest difference from the expected rescaling was below
0.000000000001. A fresh delta under high flow or missing returning
deep salt in the Bosporus still requires an independent test.

## Publication failure and retest

Compact files spread the full range over 65,534 intervals. The planned
limit was 0.0001 in salinity at every channel. The first implementation
failed in two regions. We kept the limit and registered a [second
test](precision.md). Only the three affected networks now opt in to
`publish_salinity_f32` under `[salt]`. This uses the existing 32-bit
storage for salinity in both the first write and the later pass that
adds the stratification indicator. All other fields keep their encoding.

| Maximum absolute file error | Compact | 32-bit including gates |
| --- | ---: | ---: |
| Bosporus | 0.000133 | 0.000000954 |
| Humboldt Bay | 0.000197 | 0.000001904 |
| Mississippi–Atchafalaya | 0.0000711 | 0.000000474 |

The [second result](precision.json) passed for all 7,296 values at a
cost of 14,592 extra bytes across two days. This measures storage
precision only. Neither trial predicts future observations or ranks any
forecast against another model or a held reading. Previously issued
salinity in the three affected tidal fields is unreliable. It should
stay identifiable by issue and version when analysing history.

## Reproduction

Use the revision that introduced this report, the project's native
bindings and the Python environment described in the repository.
The [audit](protocol.md), [source plan](conversion.md),
[paired test](replay.md) and [storage retest](precision.md) preceded
their respective evaluations. Run these commands from this folder
with the repository's Python packages on the import path.

```sh
python salt_audit.py
python verify_sources.py
python replay.py /private/drivers.json.gz
python precision.py /private/drivers.json.gz
python -m pytest ../../../python/tests/test_network_salt_units.py
```

The first two commands and tests work with tracked evidence. Use the
archived gzip for the simulations. The saved extraction program reads
a store in read-only mode and emits base64 of the compressed driver
snapshot. It cannot retrieve an earlier revision of mutable records
from today's store. Exact driver rows and the full runner files remain
outside this repository. The evidence includes timestamps, digests,
counts, ranges and model summaries. Reuse the archived issue receipt,
since resampling the live site would measure a different run.
