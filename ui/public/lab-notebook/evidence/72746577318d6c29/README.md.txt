# Independent period check for the two Thermalito loggers

**No measured comparison was possible in the two requested windows.** The [DWR station archive](../bay_feather_outlets_20261229/identity.json) lists WQ4 and WQ5 water temperature and oxygen instruments from August 2017. A catalog entry does not guarantee that readings are available on every date.

The [six CDEC queries](queries.json) used exactly the station IDs, event duration and two sensor numbers that returned measurements in 2024 and 2026. Only the years differed from the previous late-season requests. All six requests returned HTTP 200 and empty arrays. There were no readings, flags or sample times to check. The [earlier 2023 analysis](../bay_feather_outlets_20261229/support-2023.json) independently reported zero eligible WQ4 and WQ5 hours in its May to July window. Other branch meters in that query did report.

| August 2 to October 22 | Planned daily starts | Eligible paired starts | Oxygen-only starts | Verified forecast hours |
| --- | ---: | ---: | ---: | ---: |
| 2021 | 64 | 0 | 0 | 0 |
| 2023 | 64 | 0 | 0 | 0 |

The 08 UTC and shifted 20 UTC checks agree, as do the last-hour embargo, clock and complete-day checks. These are gaps in available verification. A zero in the table is a count of observations or launches. It must never appear as a zero forecast error or evidence of an absence of ecological stress.

DWR [described temporary water-quality instruments](https://water.ca.gov/News/Blog/2022/Nov-22/Oroville-Update-11-10-22) near the pool during another period. The report does not identify the missing WQ4 and WQ5 observations for these dates. Substituting another sonde or a regional daily product would change the experiment.

The [frozen protocol](design.md) tested fast and slower temperature paths, incoming dissolved oxygen changes, short and two-week errors, history-based water trajectory analogs, bands and exposure scenarios. No method was selected from these windows. [Synthetic tests](test.json) confirmed constant-field preservation, fully observed analog selection and day 14 timing in a fabricated complete calendar. These only test the code. Keep the original 2024 and 2026 periods as development, separately register any new transfer and retain these missing windows.

See [reproduction](reproduce.md) and the [2021](support-2021.json) and [2023](support-2023.json) records.
