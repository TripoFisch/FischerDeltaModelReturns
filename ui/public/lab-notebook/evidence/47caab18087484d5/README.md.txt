# A winter test for the Feather River split

We kept the [earlier model](../bay_feather_ledger_20261229/README.md) fixed before looking at three winters. For the first six forecast hours, spreading the slower channel's contribution over three to six hours improved on the original three-hour rule in all three winters. It lost to holding the last reading during an unusually quiet winter. The separate 2022 summer had been used for earlier release work.

These are rolling historical forecasts. Errors are in m³/s against reported Gridley discharge. A smaller root mean square error is better. All rows use the earlier common panel, fixed Pacific standard time and one hour of data withheld. Alerts are changes relative to the last reading. A single movement can affect multiple issue and lead pairs.

| Period | Matched pairs | Hold | Three hours | Spread | Caught before → after | False before → after |
| --- | ---: | ---: | ---: | ---: | ---: | ---: |
| [Winter 2022](winter-2022.json) | 7,757 | 2.554 | 1.504 | 1.488 | 51 → 51 | 5 → 5 |
| [Winter 2023](winter-2023.json) | 7,779 | 0.609 | 2.039 | 2.026 | 0 → 0 | 34 → 34 |
| [Winter 2024](winter-2024.json) | 7,256 | 12.693 | 6.924 | 6.644 | 239 → 239 | 55 → 47 |
| [Summer 2022](summer-2022.json) | 7,401 | 1.687 | 1.828 | 1.527 | 9 → 17 | 20 → 8 |

## Why there is no model change

In winter 2022 there were only two weeks with significant changes. In 2023 the gauge did not cross our change threshold on these pairs, though the reported total release dropped to zero for 23 hours. Both outlets remained positive. [Examining those zeros](quiet.json) explained the false calls. Treating the total as suspect helped in that episode but [failed an actual shutdown with delayed reports](zero.json).

Winter 2024 did meet the short-term directional comparison against the earlier three-hour control. During large changes limited to the low-flow path, only one week contributed. A flow-dependent arrival time also helped there, but the hydraulic survey did not span typical low-flow rates in the other two winters. By day 14 the original and spread scores were very close. Planned changes in releases remain critical.

See [the sealed design](design.md), [detailed checks](methods.md) and [reproduction guide](reproduce.md). The tests did not change the river model, the gauge data or public forecasts.
