# Which thermometer sees the incoming water first?

**The gate and hatchery often change in the same hour. Robinson Riffle appears to respond much later.** The short pulse forecast assumed two hours between the gate and hatchery, and five from the gate to the riffle. The first assumption was too slow for the strongest observed association, the second too fast. Keep the earlier forecast.

The [station and aerial records](../bay_feather_oxygen_20261229/geometry.md) put WQ5 near a bend and WQ4 at the gates. ORF is the fish hatchery station. FRA is Robinson Riffle. We compared the changes since the same hour yesterday. Each number below gives the offset in hours where two signals agreed most strongly.

| Period | WQ5 to WQ4 | WQ4 to ORF | WQ4 to FRA | ORF to FRA |
| --- | ---: | ---: | ---: | ---: |
| [Summer 2024](sites-summer-2024.json) | 7 | 0 | 11 | 11 |
| [Autumn 2024](sites-fall-2024.json) | 8 | 0 | 16 | 15 |
| [Summer 2026](sites-summer-2026.json) | 7 | 0 | 19 | 18 |
| [Autumn 2026](sites-fall-2026.json) | 9 | 0 | 18 | 20 |

These offsets come from a search over 61 possible values. They cannot establish where the water travelled. A shared meteorological response or daily cycle could produce a similar lag. The first summer had only 701 usable hours at the gate, against 1,909 at the hatchery. A WQ4 reading also requires an oxygen value to pass the existing paired screen.

## Could a forecaster have used this?

The [summer 2024 selection](choice.json) could choose delays from zero to twelve hours. It chose eleven hours to the riffle. The table shows the root mean square error in °C over the first twelve hours there. The pulse adds only changes measured upstream by the launch. A day-14 prediction gains nothing because no direct arrival can extend that far.

| Period | Last reading | Yesterday by hour | Gate, five hours | Gate, eleven hours |
| --- | ---: | ---: | ---: | ---: |
| [Summer 2024, selection](forecasts-summer-2024.json) | 0.974 | 0.557 | 0.557 | 0.421 |
| [Autumn 2024](forecasts-fall-2024.json) | 0.850 | 0.712 | 0.885 | 0.648 |
| [Summer 2026](forecasts-summer-2026.json) | 1.118 | 0.545 | 0.653 | 0.674 |
| [Autumn 2026](forecasts-fall-2026.json) | 1.012 | 1.034 | 1.080 | 1.013 |

No timing rule won across the three transfers. At the hatchery, holding the latest reading beat a two-hour pulse in each transfer. The five-hour pulse did not change the counts of six-hour warnings at the riffle. The temperature trajectories had already been examined separately. No matching independent issued water forecast was available. Test a changing travel time against held measurements before treating this as storage.

[Design](design.md) · [Methods](methods.md) · [Offline reproduction](reproduce.md)
