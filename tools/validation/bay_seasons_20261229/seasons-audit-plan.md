# Do thermometer support, clocks and missing data change the decision?

Are these paired results reproducible without future measurements and robust to isolated bad readings, publication delay and exposure support?

## Design

Repeat the primary predictors with all future water readings hidden at both stations. Verify every finite expected launch trajectory to absolute tolerance 0.000001°C while excluding any target-dependent clock diagnostics. For every score require the analytic identity RMSE squared equals bias squared plus centered error variance. Keep compact predictions and matching observations in the private reproducibility archive. Publish only the numerical summaries, hashes, limits and methods.

Use the old support sensitivities. Compare approved readings with exact time, expanded offsets below half a bin, all unqualified and flagged releases under the original broad rule, and the primary rule after excluding isolated spikes flanked by close readings. Derive an empirical isolated noise scale from the prelaunch record and the observed reporting increment. Flag a spike only beyond six scales with its neighbors within two scales of one another. Neither the issue nor the preceding observation can be flagged using data across launch.

Move query times 15 minutes earlier and later to test phase. Also treat the last 45 minutes of readings as unavailable and retain the preceding one-hour recency requirement. Require the same support gate. Compare paired differences under matched-member and available-case clocks separately. Within each calendar compute daily contribution and leave one weather issue out of the pooled improvement. No confidence intervals treating 15-minute readings as independent trials.

## Evidence and decision

A predictor that changes when future temperature values are hidden, or fails the common-mask arithmetic or symmetry checks, is invalid. A narrow gain that reverses under reasonable clock, quality, weather or launch exclusions remains limited. Do not treat an absent spike as proof the instrument was accurate.

## Calendar and protection

Study-only Sturgeon 2.1.3 research on the user-designated Proxmox guest, one CPU and 3 GiB. The first 42-day window runs 1 November to 13 December 2016 UTC. The second runs 1 March to 12 April 2017 UTC. No new field sites, 2025, 2026 stations, C97, protected dates, anonymous survey substitutions, model files or release changes. The July 2016 and July 2017 results in the earlier study are already known. Here they supply context only. Keep both new seasons sealed until the primary and alternative calculations are registered and frozen. Use November as first transfer and March as a second frozen transfer. Any additional exploration after unsealing must be labeled.

## Limits

Scatter inferred from adjacent readings is not a calibration certificate. Changes in actual water, turbulence or sensor placement can appear as measurement noise. A short data record cannot bound seasonal skill or evaluate long-term habitat exposure.
