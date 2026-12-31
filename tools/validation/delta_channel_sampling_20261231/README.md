# The 17 Delta instruments do not all need finer sampling

**Keep channel means as the common comparison.** Reading a smaller volume of water around each assigned station helped on average at the newly recovered sites. The entire net gain came from the Sacramento River near Sherman Island. Removing that one site reversed it. The smaller volume also lost at the independent sites with direct DSM2 comparisons.

| Sampled value | Mean station-start RMS | Lower error than channel | More than 5% worse | Variation within 25 hours |
| --- | ---: | ---: | ---: | ---: |
| Whole channel | 268.39 | — | — | 99.29 |
| Original point estimate | 263.86 | 32 of 84 | 9 | 105.70 |
| Cell containing the station | 257.20 | 32 of 84 | 7 | 100.34 |
| Limited linear estimate | 257.86 | 32 of 84 | 9 | 100.52 |
| Direction-dependent estimate | 257.70 | 32 of 84 | 9 | 100.43 |
| Mapped position on the assigned line | 270.29 | 34 of 84 | 10 | 111.29 |
| Hold the latest reading | 269.47 | 59 of 84 | 24 | 116.86 |

All errors are in µS/cm. These are 112,557 readings in 84 qualifying station-starts across all 17 sites. Five starts supplied those results. The October 3 record at GLE covered only 112 hourly groups, and the November 19 archive lacked sufficient observations at all 17 sites. A model can win on the average size of errors while losing more often. Holding the latest observation beat channel means in 59 of the 84 cases, even though its average error was slightly larger.

At Sherman Island (SSI), reading one cell instead of the whole channel lowered mean RMS from 996.72 to 778.09 in five wins out of five. The projected position on that same channel produced 779.39. Elsewhere the remaining 79 cases went from 222.30 to 224.23 with cell means. SSI sits about 298 m from the model’s assigned point, close to the 300 m limit. Before treating it differently, test the field position, depth and a second survey of the river there. Improved readings at the meter would still leave the error in the river model unresolved.

The directional estimate improved the sustained part of the error (238.62 to 224.72) but the variation got worse, especially in the later dates (110.71 to 112.75). It increased the error by over 5% in 23 of 167 eligible station-weeks. At Tom Paine Slough on August 19, the original end interpolation raised error from 249.68 to 821.71. The directional bound reduced it to 310.72, still worse than the channel. The projection alone gave 1,300.31. These are reasons to check the opening and actual flow direction before changing the measurement method.

## Checks on the rest of the network

| Location screen | Cases | Channel | Cell | Direction |
| --- | ---: | ---: | ---: | ---: |
| Newly monitored sites | 84 | 268.39 | 257.20 | 257.70 |
| Other initialized sites | 75 | 330.65 | 329.69 | 329.57 |
| Reserved sites | 24 | 370.48 | 455.12 | 460.14 |
| All position and coverage checks passed | 183 | 307.30 | 312.87 | 313.71 |
| Matched DSM2 subset | 12 | 351.10 | 448.12 | 454.49 |

On the 12 verified direct comparisons, **DSM2 QUAL averaged 443.74 µS/cm**. Sturgeon’s whole channel won all three at Antioch and all three at Jersey Point. DSM2 won all three at Bacon Island and all three at Middle River. Counting differences within 5% of DSM2’s error as ties gives three wins, six ties and three losses. Only two cell estimates and no directional estimates beat DSM2 strictly. The available competitor traces do not cover any of the 17 new sites. These are comparisons of historical runs on the matched package, with their own hydraulic states and model assumptions.

The [summary](results.json), [per-station data](station-errors.csv) and [direction checks](directions.csv) retain the controls. In the direction file, positive is flow from the channel’s upstream node to its downstream node. A sign change is a subset of these records at successive 15-minute means. It is not a separate independent sample. A simpler 24-reading screen admits 233 historical station-starts and changes the apparent ranking. It includes spatially unsupported cases.

Run `python tools/validation/delta_channel_sampling_20261231/audit.py` to check the aggregates against the station file without private inputs. The origin and location of these inputs matter. Results describe a measurement experiment on older fields and do not replace a public forecast score.

## Experiment design

This is a comparison of reading positions on six previously studied historical starts in 2026. Each run restarts the original Sturgeon concentration transport once and reads the same field for every candidate. The solver, junction updates and all source terms remain unchanged. The original restart may include information from the 35 historical initialization sites. The eight originally reserved instruments are separate. No new gauge is assimilated during the replay.

We compared these six readings.

| Label | Reading |
| --- | --- |
| channel | Total salt divided by water volume across the surveyed channel, the representation in the published map field. |
| legacy | Original point interpolation between cell centers and the end junctions, at the assigned distance. |
| cell | Mean of the finite volume containing the assigned station. |
| linear | A bounded linear reconstruction inside that volume. An endpoint mixture can affect its slope only under sustained inflow from that endpoint. |
| direction | A bounded exponential profile using the local signed discharge and the model’s dispersion length. |
| projected | Original point interpolation at the independently projected DWR location on the same channel. Never choose another channel or the lower-error point. |

### Why the exponential profile is conservative

Use the local steady equation for advection and dispersion, with constant velocity and dispersion over one cell. The existing transport equation takes diffusivity as the dispersion length multiplied by speed. Consequently the signed cell Péclet number is the sign of discharge times cell length divided by dispersion length. At a position `x` on the unit cell, the solution shape for nonzero Péclet number `p` is

```
S(x, p) = expm1(p x) / expm1(p) - 1/p + 1/expm1(p)
S(x, 0) = x - 1/2
```

Each shape integrates to zero over the cell. The code blends the linear and exponential shapes using one minus the exponential of the negative fraction of cell volume passing during the previous 15 minutes. It uses the mean discharge interpolated between the two end flows. The smaller of the two neighboring concentration differences limits the signed slope. Opposing differences set it to zero. The slope vanishes at an outward-flowing end or a reversal in the three contributing steps, so the downstream mixed water cannot pull the end concentration toward an unrelated branch. The reconstruction is a diagnostic. It never advances or writes a tracer. The synthetic tests check the integral, extrema, sign, reversal, slack water and source inventory.

### Matching rules

Each prediction is compared at the exact observed quarter-hour after its start. Five starts provide 336 hours and the last provides 332. A site qualifies for a period if it has an observation in at least 80% of its expected hourly groups. Every station-start has one vote. Compute RMS in µS/cm within each case and site before averaging. For each 25-hour block, separate the mean error from deviations about that mean. Their mean squares sum to the total before taking square roots. A positive bias means saltier than observed. A fallback diagnostic requires 24 matched readings, regardless of location or complete horizon. It cannot establish a verified comparison.

The previous [station audit](../delta_cross_site_20261231/README.md) distinguishes the 17 newly registered instruments from the older and reserved cohorts. The 300 m threshold applies to the assigned point on both published geometries. BDL lacks the verified event sensor. CSE, EMM, GLC, GZL, MAL, PCT, PPT and RVB fail at least one position test. They stay in the broad diagnostic only, where data exist. The [direct QUAL evidence](../salinity_matched_reference/plan.json) applies to October 3, October 18 and November 2. A separate test checks all 53 matched dependency hashes, model package identity and every comparison timestamp and measured value. No DSM2 result can be inferred for sites absent from the common archive. The persistence baseline requires an actual reading no more than six hours old.

### Reproduce the experiment

Use a trusted local research archive and the matching model environment. `ARCHIVE` contains the six per-case directories listed in the [input digest record](../bay_channels_20261229/case-inputs.json). The original private restart objects also carry historical arrays. The solver uses only the first nine state items and neither reads nor fits target observations. The comparison independently verifies the observation files after estimates are sealed.

```sh
export PYTHONPATH=python
study=tools/validation/delta_channel_sampling_20261231
python "$study/checks.py"
python "$study/seal.py" "$ARCHIVE" "$NEW_LOCK"
python "$study/compare.py" "$ARCHIVE" "$NEW_LOCK" "$QUAL_PACKAGE" "$NEW_RESULTS"
python "$study/direction.py" "$ARCHIVE" "$NEW_LOCK" "$NEW_RESULTS/directions.csv"
```

The initial alignment test stopped before scoring. The earlier verification file called Old River at Highway 4 and Victoria Canal near Byron by their station IDs, OH4 and VCU. The alignment check now accepts an exact catalog ID when the descriptive label is absent. It still requires a unique index, identical timestamps and equality of every measured and persistence value. The [first seal](initial.json) and [confirmed seal](sealed.json) give the same hashes for all six reconstructed fields. Only the comparison reader changed. Neither lock refers to the live or prospective forecast studies.
