# Verification at two previously unscored western marsh gauges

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

## Freeze before looking

Only metadata and geometry from [the position study](western-gauges.md)
are available. No observations from either new gauge have been retrieved.
The original pressure pilots are known, along with some additional
restored-area runs. Freeze the following three options on **all six**
starts before attempting an independent retrieval.

* The unchanged initial study control (base).
* Surveyed channel-turn losses (bend) from the prior pressure study.
* The original rim arrangement of the 393-cell Bradmoor restoration
  scenarios. Use the original layout because it was planned first.
  The north sensitivity does not establish real opening locations.

Preserve the unchanged historical gate controls. Use SNC in channel 476
and CYG in 474 at the board coordinates. Sample both alternate CDEC
positions as a fixed sensitivity. Do not examine other gauges or dates,
interpolate through a gap or select a station position using observed
error. No extra time series may enter a restart, forcing, fitting or
control choice. The pressure study is unchanged by this separate challenge.

## Trajectory checks

Reproduce the three original trajectories. Measure channel stage
from the same instantaneous water solution and EC from the existing
Sturgeon transport solver at the registered hydraulic distances
and quarter-hour UTC timestamps. Keep the original 43 model outputs
and monitoring arrays unchanged. Require reproduction of every saved
original prediction within 0.00001 µS/cm and the pressure study's
mass, stage and wetting tests. Preserve the time-series hashes before
network retrieval. If any solve fails, log the failure and decide
whether a matched subset exists before seeing the supplemental data.

## Observation and decision rules

Retrieve CDEC sensors 1 and 100 event records for the six periods only.
Use fixed UTC−8 for JSON time labels and civil request times. Require
exact quarter hours, unique equal logger and observation stamps,
supported units and blank flags. Keep stage within ±20 ft and EC
within 1–60,000 µS/cm. Use the same isolated-peak screen as the earlier
Beldon check, retaining the basic quality mask separately. Cross-check
hourly reports. No substitutions for missing or conflicting timestamps.
Report support per site, instrument and date. Require at least 24 paired
EC readings in a band and 400 paired stage values per issue for timing.
Do not score an unsupported comparison.

For EC compare RMSE, MAE and bias as equal station-start averages over
the whole period, the first five days, week two and day 14. Include
sensitivity to removing the single largest error and a ±3% perturbation,
and the latest supported issue sample within one hour when available.
The ±3% range tests sensitivity. Actual uncertainty remains unknown. For stage compare
absolute and de-meaned RMSE and relative phase against Collinsville.
A change transfers convincingly only if it lowers mean EC error and
de-meaned stage error, improves both on a majority of supported
site-starts, worsens no site's mean EC by over 5% and the direction
holds at the paired position. Clearly report station-specific losses.
Require at least four supported dates at each site before interpreting
a transfer. This is a blind gauge challenge within existing historical
dates. There is no independently confirmed DSM2 forecast pair for these
sites. Do not use it to select a replacement for the prior benchmark.
