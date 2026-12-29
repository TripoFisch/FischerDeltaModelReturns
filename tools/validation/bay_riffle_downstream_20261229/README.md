# Accounting for autumn cooling helped the lower Feather River

**A change in upstream temperature arriving along two paths reduced day-14 water temperature error by 14% in 2024 and 7% in 2026.** The older public [hatchery objectives](../bay_riffle_target_20261229/design.md) change on specific dates. This comparison assumes that a corresponding change in temperature affects both the low-flow reach and water passing through Thermalito Afterbay. We have no direct measurement of water entering the reservoir on these dates.

The [2023 selection](choice.json) favored using the scheduled change with the Afterbay represented by one mixed volume. We locked that choice before these transfers. The earlier studies had already examined temperatures in both later summers.

## Error over the 14 days and on day 14 alone

Values are root mean square error in °C. The three lower gauges are FTA near the return, FOW and Gridley. The eight-station check also includes five Sacramento River gauges, whose predictions stayed unchanged.

| Comparison | [2024](scores-2024.json) | [2026](scores-2026.json) |
| --- | ---: | ---: |
| Lower Feather, last reading | 1.041 / 1.304 | 1.149 / 1.412 |
| Lower Feather, previous forecast | 0.828 / 0.903 | 0.995 / 1.085 |
| Lower Feather, limited three-day change by river only | 0.809 / 0.862 | 0.969 / 1.038 |
| Lower Feather, selected two-path forecast | 0.737 / 0.780 | 0.906 / 1.006 |
| Eight stations, previous forecast | 0.578 / 0.669 | 0.699 / 0.795 |
| Eight stations, selected forecast | 0.529 / 0.608 | 0.652 / 0.755 |

The 96 starts overlap. Testing seven disjoint fortnights still reduced daily error in [2024](stress-2024.json) and [2026](stress-2026.json). Removing all starts from August 17 to 30 turned the 2026 daily gain into a 0.051°C loss. The strongest contribution came from forecasts near a specific temperature change. A competitor forecast on these exact dates was unavailable.

## Did thermal warnings improve?

Counts were unchanged. The narrower window had [ten separate dates in 2024](exposure-2024.json) and [two in 2026](exposure-2026.json) below its lower limit. There were no warm daily means above the upper limit. This test offers too little evidence for a claim about detecting heat or fish exposure.

The results justify testing the method independently and against a warming schedule. Keep the existing public forecast. [Decision criteria](design.md) · [Methods](methods.md) · [All variants](results.json) · [Offline reproduction](reproduce.md)
