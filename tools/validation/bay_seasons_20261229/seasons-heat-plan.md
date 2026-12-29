# Can two thermal time scales handle an autumn cooling or spring warming event?

Can the forecast air anomaly warm the slow background and the near-bed contrast at different rates without double-counting the last day?

## Design

Center the model air trajectory on the first forecast day as in the earlier failed response. Hold the prior day’s water residual fixed, add 0.25 times a filtered air-change anomaly to the harmonic solution, and compare against the prior day-one air response and the independently chosen fortnight24 control. The anomaly uses trailing daily air means. It starts from the initial air mean and responds at each 15-minute midpoint. The primary weather response is a 50/50 combination of a 24-hour and a 120-hour first-order reservoir.

Two independent alternatives challenge that design. First keep just the 24-hour response while retaining the held water offset. Second replace the persistent water residual with the previously specified robust three-day drift, and drive the 24-hour atmospheric response with the deviation from its own straight line through the first and last modeled day means. At both ends of that line use a constant continuation. Separate long-period changes already represented by the water trend from shorter weather disturbances.

Repeat on nearest-grid forcing and the common six-hour cadence. The entire air trajectory is a retrospective forecast product. Do not use a future water reading or a verified future air observation. Compare all air methods on the same observed water times and retain late-lead and thermal exposure diagnostics from the earlier plan.

## Evidence and decision

Require the primary pair of reservoirs to reduce pooled RMSE relative to both earlier frozen estimators in each season without degrading any issue or days 8–14 by over 0.1°C. A change that reverses at common 6-hour cadence or the nearest grid cell remains exploratory.

## Calendar and protection

Study-only Sturgeon 2.1.3 research on the user-designated Proxmox guest, one CPU and 3 GiB. The first 42-day window runs 1 November to 13 December 2016 UTC. The second runs 1 March to 12 April 2017 UTC. No new field sites, 2025, 2026 stations, C97, protected dates, anonymous survey substitutions, model files or release changes. The July 2016 and July 2017 results in the earlier study are already known. Here they supply context only. Keep both new seasons sealed until the primary and alternative calculations are registered and frozen. Use November as first transfer and March as a second frozen transfer. Any additional exploration after unsealing must be labeled.

## Limits

The two air time scales represent sensitivity to atmospheric heat flux. No field surface heat budget, actual thermocline or absolute air-to-water conversion was measured.
