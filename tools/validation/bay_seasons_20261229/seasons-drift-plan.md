# Can seasonal thermal memory beat a fixed summer decay?

Would cold-season temperatures benefit more from continuing a recent slow drift or from a persistent water-mass offset?

## Design

Leave the previous four harmonic periods and fitted amplitudes unchanged. Compute each completed local residual day’s mean when at least 80% is present. Calculate the spatially independent within-site median slope of those means over all valid pairs at least three days apart. Freeze this robust slope in degrees Celsius per day at launch. If fewer than seven days are supported do not estimate the slope.

Compare two fixed alternatives to mixed_relax without weather input. First, hold the last day’s residual instead of exponentially forgetting it. Second, start with that same residual and continue the estimated slope with a 72-hour decay on its rate. Add three times the daily slope multiplied by one minus exp(−lead/72) to the persistent residual. This bounds the long-run drift by three extra days of the prelaunch slope. Do not tune the time constant from these records.

To isolate slow thermal memory from a true seasonal tendency, retain a third local control equal to the unmodified fit plus the current residual with a one-week decay. Track slow error in observed daily means separately from within-day fluctuations. Use the warm and cold tail measures and issue coverage from the frozen summer comparison.

## Evidence and decision

The slope-continuation formula is primary. Require improvement over mixed_relax on matched bins in each season, at both stations overall, and no 0.1°C site/issue or season-level late-lead increase. Also compare against every earlier simple control. Treat other choices as exploratory, irrespective of rank.

## Calendar and protection

Study-only Sturgeon 2.1.3 research on the user-designated Proxmox guest, one CPU and 3 GiB. The first 42-day window runs 1 November to 13 December 2016 UTC. The second runs 1 March to 12 April 2017 UTC. No new field sites, 2025, 2026 stations, C97, protected dates, anonymous survey substitutions, model files or release changes. The July 2016 and July 2017 results in the earlier study are already known. Here they supply context only. Keep both new seasons sealed until the primary and alternative calculations are registered and frozen. Use November as first transfer and March as a second frozen transfer. Any additional exploration after unsealing must be labeled.

## Limits

The residual can contain a tide-stage error, freshwater pulse, sensor drift or synoptic weather. A low-frequency fit is not a direct measure of the season’s temperature trend.
