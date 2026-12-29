# Did Rio Vista temperature anticipate the September gate change?

Registered on 29 December 2026 UTC before the indicated numerical trials.
Use the six historical development starts from the Bay hybrid research
archive, Sturgeon v2.1.3 with its guarded salt restart and unchanged eight
excluded sites. The 2026 archives begin on August 19, September 3, October 3
and 18 and November 2 at 08 UTC for 336 hours and November 19 at 12 UTC for
332 hours. Preserve observed boundary reconstructions and all external inputs
except the stated gate changes. No independent holdout. Leave the protected
reserve sealed. No production changes. Compare against the previous margin
control at identical observed times. These replays cannot establish skill on
a live 14-day forecast.

## What the agencies say

- [The July 2, 2026 major amendment, condition 9.1.3, page 15](https://nrm.dfg.ca.gov/FileHandler.ashx?DocumentID=239621#page=15) sets the 2026 rule. Summer action begins upon the three-day salinity trigger at Beldon Landing or by July 1. After 60 days, continuation depends on a three-day Rio Vista temperature below 20 °C, with October 31 as an end date. This is the minimum required action. Other decisions can keep a gate in the same regime.
- [CDFW's consolidated A4 permit](https://nrm.dfg.ca.gov/FileHandler.ashx?DocumentID=249617#page=2) dates the A3 change to July 2 and repeats that 2026 provision on page 106. Page 8 describes the boat lock remaining open for fish passage except for temporary changes for vessels. [November 18 vessel passage hours](https://dbw.parks.ca.gov/pages/28702/files/20261117_smscg_boat_lock_hours_update_notification.pdf) do not specify the state of the hydraulic opening.
- [The agency log](https://data.cnra.ca.gov/dataset/e76622ca-b6e9-4e78-a08e-deb9580d49b3/resource/265729e9-4ac0-469e-828b-2564ac077689/download/smscg-log.xlsx) records July 1 tidal operation, September 8 opening, October 26 resumption of tidal control and November 25 opening. The ledger does not state the cause of each transition. Its clock is unresolved between Pacific standard time and local civil time. Both are compared.
- [DWR's summer-fall synthesis](https://www.water.ca.gov/-/media/DWR-Website/Web-Pages/Programs/State-Water-Project/Endangered-Species-Protection/SFHA-Synthesis-Report-Final-Version.pdf#page=137) used [RVB](https://cdec.water.ca.gov/dynamicapp/staMeta?station_id=RVB) as a Rio Vista water-quality reference. It does not identify the operator's actual control instrument. Use [RIV](https://cdec.water.ca.gov/dynamicapp/staMeta?station_id=RIV), a nearby satellite-linked feed, as a sensitivity test. The two cards show separate telemetry paths. They do not prove independent sensors.

## Scope before obtaining readings

The operating log and published rule were known before registration.
The first five study plans already include readings for the river or gates.
No new Rio Vista temperatures were inspected for this study. The instrument
cards were available. No 2025 data or reserved verification dates.
The two relevant dates are August 19 and September 3. October and November
are outside this **summer action** once the September end is observed.
Never use this provision to infer an October or November decision.
Check the actual operation and archive settings separately on all six
dates. No future log data or samples may enter an issued calculation.

Use 2026 public CDEC readings only from August 5 through September 17
for the two proxy instruments. No training on measured gate timing.
Keep UTC−8 labels for CDEC JSON, using civil-time bounds on retrieval.
Match observation and logger stamps. Reject duplicate, missing,
flagged, off-grid and implausible readings outside 0 to 35 °C.
Require at least 90% of possible quarter-hours or hours each day,
and coverage in each six-hour interval. Use RVB sensor 25 event
observations in °F converted to °C as primary. Compare hourly 25 at
both stations, and computed daily 25 and 146 if provided. Preserve
raw support, timing, units and checksums. Do not manufacture an
uncertainty bound from the difference between two gauges.

## Three checks

1. Use three complete consecutive days, ending at midnight standard
   time or later on August 30, after the known July 1 activation and
   60-day minimum. Measure the difference between availability of
   a sub-20 °C three-day average and the September 8 transition, using
   both workbook clocks. Treat this as an observed-trigger scenario
   with no publication delay. Check civil-day windows and a rolling
   72-hour mean separately, and perturb all readings by ±0.2 °C to
   measure sensitivity. No offsets will be adjusted to align the result.
2. Try three no-future predictions of the transition at both starts.
   Hold the last complete daily reading, fit a straight slope to
   seven complete daily means with slope halved every three days,
   and extrapolate the three-day mean difference as a cooling front
   that persists three days before leveling off. Use only individual
   observations strictly before issue. Compute rolling three-day daily
   means from observed and then predicted values. No trigger in the
   window means continuation throughout. The 14-day end is used for
   scoring active interval membership only. Do not substitute it as
   an event date.
3. Compare the five-minute agreement of each schedule with the observed
   seasonal regime. Keep August outages separate. Compare with the
   archived schedule, the 60-day calendar limit and persistence of the
   observed regime at issue. Prefer a rule only when it improves the
   aggregate and does no harm on either start. Report sensor and clock
   sensitivity. A forecast of the trigger remains diagnostic without
   independent event dates and data-delivery receipts. Keep actual
   operator transitions distinct from permit-based scenarios. Another
   study will be required before changing any hydraulic setting.
