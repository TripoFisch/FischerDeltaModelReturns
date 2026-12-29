# Heat and oxygen at the Thermalito gates

What can a logger four river kilometers upstream tell us before a warm pulse reaches a second logger? This test of Sturgeon transport used the Feather River diversion pool above Oroville. The targets are temperature and dissolved oxygen at WQ4. We made 14-day predictions from the preceding 48 hourly samples and scored each at its observation time. This is a reconstruction from a potentially revised archive. No issued competitor was available for the same site, time and measurement.

## What worked briefly

The temperature rule chosen in early summer did poorly later. The oxygen rule worked on paired temperatures and oxygen in two late seasons, mainly before the next daily cycle. **The 14-day and exposure checks failed.** A single suspicious episode changes the oxygen conclusion materially. Do not use these trials to make fish health decisions.

| Earlier observations | Starts used / planned | Temperature hold / selected (°C) | Oxygen hold / selected (mg/L) | Daily temperature error on day 14 (°C) | Daily oxygen error on day 14 (mg/L) |
| --- | --- | --- | --- | --- | --- |
| May–July 2024, selection | 14 / 39 | 0.704 / 0.421 | 0.132 / 0.087 | 1.064 / 1.057 | 0.233 / 0.200 |
| May–July 2026, previously examined | 33 / 39 | 0.373 / 0.791 | 0.071 / 0.094 | 0.798 / 1.007 | 0.242 / 0.243 |
| August–October 2024, new | 62 / 64 | 0.623 / 0.813 | 0.165 / 0.100 | 1.471 / 1.282 | 0.298 / 0.231 |
| August–October 2026, new | 62 / 64 | 0.494 / 0.715 | 0.219 / 0.116 | 1.582 / 1.690 | 0.427 / 0.358 |

All cells show root mean squared error, smaller being better. Temperature and oxygen columns without a day number use hours 1–12. Both day 14 columns also show holding the launch reading first, selected method second. A simple daily mean matched or beat the selected oxygen forecast by day 14. Many overlapping starts see the same events. Only 1, 4, 5 and 5 launch windows respectively had disjoint 14-day horizons.

## Why both kinds of support matter

On October 5–6, 2026 WQ4 returned 128 consecutive quarter-hours with exactly 32°F and 0.0 mg/L. Neither field carried a flag. Adjacent WQ4 readings were 53.3°F and 8.2 mg/L just before, 55°F and 7.8 mg/L just after. WQ5 stayed between 7.6 and 8.0 mg/L for all 128 measurements. An instrument or telemetry fault is plausible. We cannot verify what happened locally without independent information.

These zeros fail the pre-existing paired temperature range screen. With the same 62 launches, including the 32 additional hourly oxygen values increases first-12-hour error from 0.116 to 0.999 mg/L for the selected pulse. The daily mean scores 0.997. Starting from oxygen alone adds two launches, making 64. The pulse then scores 1.421 against 1.103 holding and predicts 45 physically impossible negative concentrations. Clipping negative outputs makes little difference. On these 64 launches a 6 mg/L screen lasting at least six hours in a day misses 27 of 28 low readings counted as forecast-days and gives 27 false alerts. These counts include repeated predictions of only two affected calendar days. Keeping the last paired reading, or borrowing an upstream mean plus an observed local offset, eliminates repeated false alerts from the two extra launches but misses a raw low. Preserve the reported low and mark the status unresolved.

Read [the physical and statistical tests](methods.md), [frozen comparison](design.md), and [replication instructions](reproduce.md). The primary results use launches at 08 UTC. All alternatives chosen after seeing the late seasons remain development tests.
