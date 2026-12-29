# Rebuilding the physical water paths

The measured tide at Marollegat did not have to travel through Stavenisse. The single-path model made it do so. Putting more accurate depths on that same path reduced its ordinary-tide error by only 14 cm, leaving nearly a metre. A new branch through Engels Vaarwater cut that miss to 31 cm. Allowing separate paths around the western shoals reduced it again to 21 cm, at the same barrier dimensions.

## Separate the mechanisms

Lower is better. The ordinary columns are water-level RMS errors in centimetres at the three gauges, followed by their equally weighted mean. The storm column is the same mean during Pia. All rows use the 300-second step and the identical observed exterior on each clock. The storm and ordinary periods have different lengths. See [the clocks and measurements](../bay_dutch_20261229/zeeland.md), [model survey](mapping.md) and [hydraulic assignments](routes.md).

| Waterways and opening | Binnen | Stavenisse | Marollegat | Ordinary mean | Storm mean |
|---|---:|---:|---:|---:|---:|
| Outside water level copied inland | 37.81 | 50.94 | 65.29 | 51.35 | 72.25 |
| Original model | 17.90 | 34.50 | 110.20 | 54.20 | 49.14 |
| Original network, surveyed opening | 18.56 | 26.64 | 107.98 | 51.06 | 47.86 |
| Same opening and old eastern axis, all wet intervals | 17.36 | 34.52 | 96.38 | 49.42 | 44.19 |
| Same but deepest interval only | 17.49 | 35.07 | 96.25 | 49.61 | 44.20 |
| Same but mobile bed below −4 m only | 18.49 | 39.47 | 92.74 | 50.24 | 44.69 |
| Synthetic fork with borrowed profiles | 18.25 | 24.53 | 105.19 | 49.32 | 46.54 |
| Survey fork, surveyed opening | 10.07 | 14.20 | 30.73 | 18.33 | 31.63 |
| Three inlets, original opening | 25.36 | 27.72 | 37.84 | 30.31 | 32.90 |
| Three inlets, surveyed opening | 9.83 | 11.13 | 21.05 | 14.00 | 30.89 |
| Three inlets, effective area | 3.68 | 5.33 | 9.47 | 6.16 | 34.74 |
| Three inlets and side storage at −4 m, surveyed opening | 11.58 | 10.14 | 16.29 | 12.67 | 31.37 |
| Same side storage, effective area | 3.86 | 5.47 | 7.53 | 5.62 | 35.80 |

The final two opening rules are physically distinct. The surveyed dimensions retain the existing discharge coefficient. The historic effective area already represents contraction. Applying that area once, without the factor a second time, increased the modeled half-cycle volume on the three-inlet graph from 815 to 860 million cubic metres in ordinary tides. The latter led to a larger storm error at Binnen, where the bank station lies 1.11 km from the nearest section. The same problem appeared across branch variants. The [warning experiment](pia.md) separates barrier operation from geometry. The better ordinary scores cannot override this local failure.

The fork also changes arm lengths, side storage assignment, how cross sections are supported, and where each gauge is sampled. These are related interventions. Their combined effect says nothing about the causal contribution of junction topology by itself. The direct synthetic change still missed by over a metre at Marollegat.

## What happened on the flats

The full-active model includes the entire connected surveyed width in conveyance, including some places where side storage is a better representation. At zero reference level the −4 m split moved 147.876 km² and 243.615 million m³ into lateral reservoirs, keeping exactly the original survey area and volume. A second split at −6 m removed more active width. In the three-inlet network its ordinary error with the surveyed opening was 13.82 cm, compared with 12.67 at −4 m and 14.00 when all water was active. The corresponding storm errors were 31.67, 31.37 and 30.89 cm. There is no consistent advantage for one threshold.

The native reservoir input requires positive area at its first elevation. All 216 original side-storage attempts stopped at that check. [This change in the first bin](pools.md) retained each survey integral at the tested levels. The second series kept both physical opening sizes and freely exchanging sensitivities. All stopped attempts remain in the original files. See [profile budgets](profiles.json), [the ordinary rerun](braidwet-continuous-300.json) and [the storm rerun](braidwet-pia-300.json). The strict 00 and exact masks, both steps and the partially initialized calendar remain in the full results.

## A finer solver and a different river are separate tests

The first input method measured each cross section over a distance proportional to grid spacing. At twice the resolution it therefore chose a new set of depths and widths. The [original ranking and refinements](refinement.json) rejected the first fourteen combinations for numerical failure, a material change at a station or an eligibility loss. The next, the survey line with lateral pools above −4 m and the effective opening, met the numerical conditions. Yet it left an 86 cm ordinary error at Marollegat. It represents the branches as equivalent sections and side water, with a single path carrying momentum. A smaller change on refinement is distinct from evidence of a correct route through the estuary.

For the first three-inlet trial, the solver at 750 m stopped after 187 five-minute steps during the ordinary test. Its last large change was at **channel 7 point 3**. The [native loops](../../../crates/fdmr-math/src/saint_venant/mod.rs) use zero-based indices. The [input builder](profiled.py) puts the retained Veerse Meer fairway first, then the survey channels in [this order](anchors.json). The message therefore refers to the fourth section of the western link named `west`, the seventh survey link. At the finer spacing its minimum section fell from 10,624 to 9,124 m² and effective depth ranged from 7.41 to 30.66 m. At the same fork the final section of the Schaar continuation, `schend`, shrank from 11,375 to 5,599 m². The separate first Schaar link did not halve. The exception locates the numerical failure, without proving which physical change caused it.

Two distinct follow-ups were kept outside the initial ranking.

1. Insert an interpolated cross section halfway between each original pair. Keep the original survey geometry and require area and storage at all three levels to agree. With the surveyed opening, the full-active network and both finite storage thresholds passed on this unchanged geometry. The maximum change in any station RMS for the full-active test was 0.30 mm. The storm and ordinary means changed by under 0.10 mm.
2. Rebuild the surveyed sections using a fixed 3 km radius and trapezoidal endpoint support. Every one of these 108 tests at both resolutions and across the three calendars failed. The fixed radius alone did not remove the sensitivity to section construction. A dry reach or failure to converge has no water-level score.

See [each cross section and storage curve](footprint-inputs.json), [pass and failure ledger](footprint-checks.json) and [the separate question](zeeland-resolution-plan.md). A stable fixed geometry warrants a distinct out-of-sample test. This does not change which model is eligible under the first selection rule.
