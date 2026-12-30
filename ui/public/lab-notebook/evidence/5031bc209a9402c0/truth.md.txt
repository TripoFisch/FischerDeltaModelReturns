# How close were the original Delta weather forecasts to measured air conditions?

Did the dated forecasts predict air conditions better than holding the last reading, and where are measurements missing?

Verify the six selected public GFS runs on the MTR 116,114 footprint. Score six-hourly targets from the first valid six-hour cycle after each origin to the last supported one at or before 336 hours. Request only configured airport and marsh station air fields in these windows from the open verification archive. Use those observations for verification only. Respect the Delta station definitions and source units. Do not use future observations, retroactive fetches or the reference archive in the driver or for a hold baseline. Only compare a pre-origin hold if an independently dated issue-time snapshot supports it.

Per issue and horizon bucket report matched rows, mean error, MAE and RMS error for each auditable field. Use station-specific averages from readings within 30 minutes of a target, then equal weight across stations with at least two stations present. Include station spread or site-specific errors. Separate first 48 hours, through day five, through day seven and the rest to day fourteen. Report missing values, mismatched units, station count and coverage. Distinguish regional station averages from a gauge exactly inside this field.

No hold baseline without evidence that an observation was available before the issue. Exclude unsupported source fields from skill conclusions. No tuning, no comparison against a forecast issued after the target and no projection of weather errors into water scores.

Retrospective diagnostic on the private compute guest. Only previously studied forecast issues, no protected dates, no new production inputs or releases. Register before results and retain the failed controls. Use public records only and preserve URLs, hashes, dates, sampling rules and limitations, without archiving raw observations in the repository.
