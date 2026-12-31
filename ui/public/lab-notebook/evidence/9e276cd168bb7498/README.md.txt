# What the channel and shoal test tells us

At China Camp the tide moves enough water to matter. Our first attempt to mix that water made the temperature and salt forecasts worse. The largest salt improvement came from changing the concentration of the incoming water. A simpler tide repetition with the same adjustment beat the more complicated exchange calculation at both salt stations.

**Keep all five physical variants out of the operational forecast.** The next test should separate the incoming salinity bias from the excursion of a moving salt front. For temperature, investigate heat transfer across the bed and air with independent measurements. The unexplained heat budget here was too large to treat as a weather signal.

[Every measured location](STATIONS.md) has a separate row. These experiments concern the Bay mesh downstream of the Delta. They provide no new score against DSM2.

## What water did we move?

We used a frozen native Bay grid with 8,170 nodes. We took all 12 current water-quality gauge assignments and followed connected triangles around each one. A single spatial rule separates adjacent shallows and deeper water. Eleven locations met the depth-contrast requirement. At Beldon Landing (BDL), the two mean depths differed by a factor of only 1.31 at 5 km. Its other two radii failed too.

The China Camp neighborhood at 5 km includes 34.4 km² of shoal at a mean resting depth of 2.46 m and 21.9 km² of channel at 12.88 m. The simulated shoal volume ranged from 45.6 to 136.7 million m³ over the historical restarts. These are model volumes. The [reserve documentation](https://cdmo.baruch.sc.edu/waf/YearlyFiles/San%20Francisco%20Bay/water%20quality/metadata/sfbwq01-12.20m.pdf#page=15) describes depth measured over a sensor at the pier.

The [physical plan](PLAN.md) describes the three initial alternatives. We integrate positive depth over the actual triangles, cutting at the zero-depth line. At each common edge we split current at the reversal point and integrate depth times normal velocity. The first alternative routes only the change in shallow volume through the channel. The second also exchanges opposing flows. The third reconciles all flows with both volume changes by minimizing the cross-section weighted change in normal velocity.

Each time step balances old tracer inventory, new imports, exchanges, exports and remaining inventory. The two implicit equations use the departing box concentration for each export. Their positive diagonal exceeds the absolute off-diagonal, so the next concentrations stay in the range of the initial and incoming water. Temperature and salinity use constant-property volume weighting. These checks do not establish true thermodynamic heat or salt mass accuracy.

At China Camp the projected historical transfer required an adjustment of 1.95% of total gross transport. Across all radii, the largest relative volume and tracer closure errors in the original tests were below one part in a trillion. The 8 km Collinsville (CLL) patch exceeded the 25% adjustment guard in all 11 restarts and in the forward trial. That scale fails even as a numerical approximation to the supplied currents.

## What the gauge can tell us about volume

Across 263 adjacent, matched hours, changes in modeled depth missed changes in the [pier record](https://www.ndbc.noaa.gov/data/realtime2/SCQC1.ocean) by 0.136 m root mean square. Using the archived levels from those actual hours gave 0.089 m. The sonde and modeled bed need not have the same vertical reference, so their absolute difference cannot be read as a bed error.

We also [asked what a uniform rise would imply](VOLUME.md). We applied the measured change uniformly over the preceding shoal water surface, using the same bed and wetting rule. The observed change at the pier is real. Its spatial extension is an assumption. The implied mean absolute hourly volume change was 7.95 million m³. An unchanged volume missed by 9.40 million m³ root mean square. Repeating the hydraulic cycle missed by 4.70 million, and the contemporaneous archived levels by 3.07 million.

The repeated series got the direction right in 177 of the 185 changes with a clear sign after allowing for one-decimal depth reporting. Only 137 of the 263 predictions were within the corresponding rounding band. That band describes reporting precision alone. A separate sensor transect or measured discharge is needed to verify the true water volume.

## Forecast tests and their clocks

* **Historical restarts.** There were 11 daily starts at 00 UTC from 19 through 29 December 2026. Each used the preceding 26 hourly samples of NOAA source quality and depth-mean current and water level from the two-hour archive. Intermediate levels and currents were interpolated between earlier hours only. The forecast repeated the preceding 24.8412-hour tidal cycle. The latest target was 30 December at 20 UTC. Maximum lead was 284 hours. These are retrospective tests using archived fields. Their original publication times cannot be certified.
* **Withheld forecast fields.** The issued 31 December cycle gave 26 hourly source samples through 1 January at 01 UTC. We withheld the next 20 hours of source quality while driving the boxes with the already-issued hydraulics. At China Camp the projected option missed the withheld shoal mean by 0.85°C and 0.43 psu. Repeating the shoal mean missed by 0.33°C and 0.19 psu. Across 11 patches, projection beat both box controls at three for temperature and five for salinity. These are numerical checks only.
* **Prospective extension.** We froze two forward calculations at 05:29:47 UTC on 31 December before any target measurement. One starts from uncorrected source fields, the other from the station-corrected fields already in the issued cycle. Both use the supplied future currents and levels. There are 292 hourly targets per patch from 1 January at 22 UTC to 14 January at 01 UTC. The receipt's 01:15 limit rounds down to the last available hour. Future verification remains pending.

## What failed against real measurements?

The [observational comparisons](MEASURE.md) use the earliest eligible restart once per measured time. Overlapping windows are also reported separately. We compared the predictions to 274 distinct readings at China Camp. All 1,097 paired temperature and salt observations in the matching window agreed with the later NDBC file at their original timestamps. Pier 15 records at 17 minutes past the hour required two bracketing predictions. They remain separate from the exact-hour tests.

| China Camp method | Temperature error (°C) | Salinity error (psu) |
|---|---:|---:|
| Hold the initial source node | 1.22 | 8.06 |
| Repeat the source node | 2.00 | 8.39 |
| Route the shoal volume change through the channel | 2.89 | 8.61 |
| Also exchange opposing flows | 3.00 | 8.67 |
| Match the modeled flows to volume changes | 2.54 | 8.53 |
| Contemporaneous source at that node, hindsight | 1.12 | 8.28 |

Changing radius did not rescue the projected forecast. Its paired temperature and salt errors were 2.13°C and 8.42 psu at 3 km and 2.41°C and 8.48 psu at 8 km. At 5 km it beat both node controls at only three of 11 temperature sites and neither salt site. China Camp temperature error was 2.96°C at low water against 2.06°C at high water. The good direction of bulk water movement did not translate into accurate water quality.

For the existing 11.9–21.9°C thermal screen, projected flow put all 274 readings inside the window. It produced 152 extra indications and zero misses. Holding the adjusted node, which gave a superficially attractive 1.00°C error in the next test, suppressed every indication and missed all 122 true in-window readings. This screen says nothing about fish presence.

## Why the source matters

The contemporaneous source node averaged 8.13 psu too salty at China Camp. We [tested three explanations](ALTERNATIVES.md) after the first losses. Nine starts had sufficient measurements in previous publications within the six-hour recency limit. There were 90 supported station restarts for temperature. No later reading entered the input.

1. Adjusting incoming water by the earlier measured-to-modeled salinity ratio reduced China Camp error from 8.53 to 1.97 psu. Repeating the node on the same adjustment reached 1.92. Holding the earlier measured mean gave 2.08 and using the last reading gave 2.84.
2. Repeating the unresolved part of the prior heat budget increased temperature error from 2.03 to 2.15°C on the adjusted exchange. At China Camp, 183 of 432 box-hours requested more than 1,000 W/m² in absolute value. Unresolved advection can appear in this residual. A meteorological forcing estimate cannot be inferred from it.
3. A separate freshwater replacement hypothesis needed 3,546–4,702 m³/s at the shoal. The whole Delta's CDEC net outflow index on those dates was 125–447 m³/s. The two quantities have different spatial and timing support. This scale discrepancy and 3.34 psu error make local missing discharge an unconvincing explanation.

The [return test](PRISM.md) keeps flood water in arrival order and releases the newest parcels first. Its more extreme variant lets opposing flows return immediately. The latter improved on the ordinary adjusted exchange at eight of ten temperature sites. China Camp error fell from 2.03 to 1.66°C. That still lost to holding the source, and its salt error rose from 1.97 to 1.99 psu.

Pier 15's earlier reports were about 35–59 hours old. We retained their exclusion from the main test and separately allowed up to 72 hours at both sites. This provided ten starts and 245 distinct readings at Pier 15. The prior mean missed by 1.05 psu, adjusted exchange by 0.81 and adjusted repetition by 0.73. For China Camp on the delayed rule those errors were 2.11, 1.99 and 1.94 psu. Two locations in one short period support testing the incoming water elsewhere. They cannot justify a general correction.

## Reproduction and future scoring

The [station table](STATIONS.md), public aggregates and receipt links can be checked in a source checkout with the standard library. The separate small numerical tests use the project's numerical environment and the native reach reader.

```sh
P=tools/validation/bay_exchange_boxes_20261231
python -IB "$P/checks.py"
export PYTHONPATH="$P:python:.:${PYTHONPATH:-}"
export OPENBLAS_NUM_THREADS=1 OMP_NUM_THREADS=1
python -BP "$P/test_exchange.py"
```

For the numerical archive, ROOT is a private input directory. It contains the source checkout at model, the frozen forecast at native-cycle/versions/ours, raw flow and mesh under mesh-history/bay/sf-bay-delta, the observation database at mesh-history/store/fdmr.sqlite and the downloaded record at china219/SCQC1.ocean. The historical ledger is the sibling file ../scoring219/ledger/sf-bay-delta.sqlite relative to ROOT. Keep immutable source copies. LOCKS is the protected output directory with the four original compressed prediction streams and receipt files. Those streams are private.

```sh
python -BP "$P/test_exchange.py" "$ROOT" "$LOCKS"
```

The full test compares all forecasts byte by byte in memory, reproduces the four score files and verifies that no outcome is available at seal time. For a new trial use an empty output folder. Run grid.py, seal.py with issued then history, verification.py, supply.py, response.py, prism.py, returns.py and volume.py with ROOT and the new folder as the first two arguments. A new prospective seal is rejected once the first observation is due. The historical and alternative studies are conditional on this specific archive.

When measurements arrive, give forward.py a separate updated data root, the **original** locked files, an actual cutoff no later than now and a new output path. The public issued receipt must match. Use a later NDBC file covering the same period for depth validation. No prediction is rebuilt. The elapsed flag describes calendar maturity only. Review missing readings and station support separately before scoring.

```sh
python -BP "$P/forward.py" "$UPDATED" "$LOCKS" "$AS_OF_UTC" "$NEW_RESULT"
```

The verification methods follow their receipt order. Measured retrospective comparisons append the contemporaneous source node. Forecast day groups count hours since the restart or extension boundary. Each date can occur in more than one lead band. Four privately sealed files support the original [numerical restarts](history.json), [forward and withheld fields](issued.json), [incoming-water tests](supply.json) and [reversible storage](prism.json). Only hashes, scripts, geometry summaries and aggregated scores are included here.
