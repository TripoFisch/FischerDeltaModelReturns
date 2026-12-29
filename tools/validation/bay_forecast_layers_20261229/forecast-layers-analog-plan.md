# Can a forecast find earlier tides that moved the same amount of water?

Can local history translate an upcoming tide into a vertical salt profile and a current difference without predicting the future salt concentration at each end?

## Design

Use only the first fortnight to form a library of quarter-hour states at each site. Create states from the fitted mean tidal current, acceleration, tidal excursion from its zero-mean harmonic primitive, and trailing absolute travel over three and twelve hours. For the prelaunch tidal proxy, use the first-half fit throughout. Include a geometric sensitivity adding the prelaunch pressure-derived profile anomaly and forecast slope. Scale each coordinate by its training standard deviation.

Match forecast states to earlier states by squared Euclidean distance after this scaling. Retain one nearest match per UTC training day and take the average of the nearest four distinct days. Test the median instead, and a phase-only version omitting the three and twelve hour travel coordinates. Use the resulting prelaunch salt difference and signed half-shear with the unmodified forecast velocity mean. Include a no-lookahead history test. Use fallback prelaunch means for shorter unsupported records and disclose counts.

## Evidence and decision

Compare errors to lunar, current-memory, last reading and fortnight mean by station and lead. Keep false opposing flows and lost turns, and judge analogs on transfer across the three Bay Point analyses. Do not fit a neighborhood size to the answers.

## Calendar and protection

Source 6309a0b3d07a467502d90a16276b7fcfcb024f0d. Days 1–28 UTC in August 2021, January 2022 and August 2022 only. Up to two preceding days of conductivity allowed. No new queries, no 2023 or May, June or September 2022 measurements, protected salinity, gate tests or deployment. Forecast issue 00 UTC on day 15 with inputs ending strictly earlier. These replays use revised historic archives and cannot establish as-issued availability. Each historical season has appeared in earlier diagnostic work.

## Limits

A repeat tidal state does not imply similar freshwater forcing, winds or available salt. The coordinates in this experiment are reconstructed prelaunch. Archive quality and physical similarity may change across seasons.
