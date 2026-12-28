# Which water brings salt into the Delta?

Six studies on December 27, 2026. The Martinez concentration estimate improved substantially at the gauge. The inland forecast got worse. Preserving the amount entering the model on each tidal day recovered most of the loss, but four of five individual stations and several lead groups still went backwards compared with the original forecast. Neither change is ready to replace the boundary rule.

## Concentration and water transport

At the Delta’s western boundary the model uses incoming water to carry salt. When it sends water seaward, the salt leaves at the network’s own concentration. A gauge reading taken on the ebb therefore does not contribute to the incoming load. Multiply the incoming volume of each five-minute step by the concentration assigned to that step. This is a conductivity-volume proxy, not a mass in kilograms.

The original November 19 issue is at 12 UTC. This experiment kept its water, initialized state, non-coastal sources, geometry and observations. The earlier study fitted two tidal frequencies to seven days. The new trial used four frequencies and 28 days to separate spring and neap tides. A second, diagnostic trial kept the new concentration pattern but removed its incoming-flow-weighted difference from the original in every 24 hour 50 minute block. This makes the amount entering over each block identical by construction. The terminal partial block is treated separately.

| Boundary | Martinez RMS error | Incoming-water mean | Port Chicago daily MAE | All withheld daily MAE |
|---|---:|---:|---:|---:|
| Original | 4166 | 23376 | 1192 | 747.50 |
| Seven days, two frequencies | 2362 | 21916 | 1799 | 827.84 |
| 28 days, four frequencies | 1965 | 21245 | 2283 | 884.84 |
| Four frequencies, original incoming amount | 2282 | 23376 | 1039 | 735.18 |

All values are µS/cm. The first column of results compares 306 measured hours at Martinez. The last uses the same 58 gauge-days across all four runs. Holding the last reading at each withheld station scored 792.85. Without initialization, daily errors were 800.9, 863.9, 920.65 and 773.49 respectively. No matching DSM2 conductivity forecast was available for this event. The period ends four hours short of day 14, and three of eight withheld stations had no daily scores.

The new fit lowered the concentration averaged over all forecast times by just 25 but lowered its incoming-water mean by 2,131. The incoming conductivity-volume proxy fell by 11.99 trillion µS/cm·m³. Independent integration agreed with the solver to less than one unit in both branches. The unaccounted fraction was below 0.14 parts per million for every budget. The fixed-amount calculation preserved each block to within one unit. It assumes the original amount was correct, something the data do not establish.

| Lead | Gauge-days | Original | Four frequencies | Fixed amount | Hold |
|---|---:|---:|---:|---:|---:|
| 1–2 | 10 | 595 | 799 | 657 | 1105 |
| 3–5 | 15 | 410 | 677 | 437 | 581 |
| 6–10 | 18 | 553 | 539 | 392 | 737 |
| 11–14 | 15 | 1421 | 1565 | 1498 | 864 |

The apparent gain in the fixed-amount trial comes from Port Chicago and the middle leads. It raised days 1–2 error by 10.3% and raised error at Collinsville, Emmaton, Antioch and Jersey Point. The unmodified four-frequency trial increased Port Chicago error by 92%. Keep both results as diagnostics only.

## Which measurements enter on the flood?

Incoming-water means below use only exact observed hours and the incoming flow of the five-minute interval ending at that observation. They differ from holding the readings across every intervening model step. The three earlier published events have different origins and conditional water inputs. November 17 and 19 overlap.

| Start | Paired hours | Mean reading | Flood-weighted reading | Difference |
|---|---:|---:|---:|---:|
| Oct 3 | 336 | 25988 | 24374 | −1614 |
| Nov 2 | 336 | 25788 | 24180 | −1608 |
| Nov 17 | 335 | 23714 | 22159 | −1556 |
| Nov 19 | 306 | 23824 | 21957 | −1867 |

On November 19, the available times covered 93.5% of incoming flow sampled on the hourly grid. On 148 flood readings conductivity averaged 22,627 compared with 24,946 on 158 ebb readings. The incoming-weighted deficit was 917 before issue, 1,628 in the first 72 hours and 1,957 in the second week. The four-frequency forecast reduced flood RMS error from 4,189 to 1,917. The flux-preserving trial raised it to 2,541. The gauge and the moving cross section need separate verification.

## Checking the clock

Only channel 441 joins the stage boundary at node 361. Inward flow is the negative of the downstream-end flow. No other channel, external flow or pool opening was attached. Across 3,984 five-minute intervals the two hydraulic solvers agreed on direction except twice and both showed 54 reversals. Sturgeon admitted 5.624 billion m³, DSM2 5.626 billion. The flow RMS difference was 27.9 m³/s, correlation 0.999997, with the closest alignment at zero lag. These are two calculations sharing a stage input. Neither is a current meter.

There were 986 gauge heights after issue. The boundary was 11.9 cm high on average and missed by 14.7 cm RMS, or 8.6 cm after removing the mean. Best alignment was ten minutes early. The previous seven days used 672 measurements as input. Their near-perfect fit is expected. The 332-hour forecast has just seven days with at least 72 quarter-hour readings for highs and lows. Their mean high and low errors were +16.0 and +12.7 cm. These figures warrant separate attention to stage forecasts. They do not show a multi-hour hydraulic clock mismatch.

## Is there a vertical signal nearby?

The archive contains separate upper and lower USGS conductivity feeds at Benicia Bridge, with 2,000 quarter-hour observations each. The region maps the two feeds to the same station, 11455780. The lower sensor was saltier at every one of the 157 common hours in the preceding week and at all 306 common hours after issue. During modeled incoming flow the mean lower minus upper difference was 3,200 before issue and 2,943 after it. During outgoing flow it was 4,726 and 3,238. These directions describe the Martinez model boundary, not measured current at the bridge.

After issue, the upper bridge reading averaged 156 above Martinez during incoming flow and the lower one averaged 3,099 above. These are different locations. The contrast supports investigating layered exchange, but cannot establish a depth weight or a fixed offset at Martinez. The archive identifies the feeds by upper and lower position. It does not give the water-column area or velocity represented by either instrument.

## Reproduction and scope

From this folder with the repository’s Python source and scientific packages on the import path, run `python -B verify.py`. The four checks rebuild all numerical reports. Run `seasons.py`, `levels.py`, `vertical.py` or `inflow.py` individually to see the full results. The earlier seasonal study used the named three published members of the historical Martinez archive only. The gate checks the archive and each input member. Historical revisions may have arrived after the simulated issue. The 28-day fit used only the 671 observed hours out of 672 at or before issue, interpolating the single gap. All 583 overlapping earlier readings from the November simulation store agreed. Over the last seven days, the original prepared input differed at 11 of 168 hours. The four-frequency trial also used a different history source.

For a full repeat in a separate research directory, use the previous local November environment with the read-only nov19-frozen package. Invoke `four.py PACKAGE mrz-resolved` and `four.py PACKAGE mrz-fixed`. The original analysis, water hashes, other input checks and concentration trace checks are mandatory. Use `height.py PACKAGE` to reconstruct heights and flows. Run `depth.py PACKAGE/gauges.sqlite` with output saved as `mrz-depth.json` before running `bridge.py PACKAGE/gauges.sqlite` in that same scratch directory. The original archive is needed for extraction. The retained subsets support all comparisons without it. Preserve time order and record newly generated file hashes separately.

The two single-thread simulations ran together in 260 seconds, with a combined memory peak of 2,527,449,088 bytes. The stage, sensor inventory and two-depth extracts took three seconds each, peaking at 63,184,896, 9,363,456 and 18,198,528 bytes respectively. The local native module digest was `1570ea445cdcbcd2622dd22c73c901a0005afd3e8142ceff73384baed0629d29`. All 53 files of the November research package matched manifest `579c43ba8bd230f2f9fe02fdb6446e70c2c193861452e2dff46b63a18ea63a3d` before and after each batch. No live system, issued forecast or protected evaluation changed.
