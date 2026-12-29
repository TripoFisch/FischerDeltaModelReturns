# Can two nearby gauges reveal a slowly changing shared water temperature?

Would a two-reservoir prediction of the shared temperature and the feeder difference improve either near-bed thermometer?

## Design

Keep only paired issues with at least 80% common historical support and a final common reading in the last hour. Use no temperature at or after launch. Decompose the two common histories into the arithmetic mean and half the feeder minus slough difference. Fit the same daily and tidal components to these two series. Exact recombination with identical 48-hour decay times must match separate fits using the same common mask within 0.000001°C.

Test a deliberately high-risk reduced heat exchange model. The shared residual relaxes over seven days and the contrast over 12 hours. This corresponds to two equal effective capacities with a common background relaxation and conservative symmetric exchange that damps their difference faster. Analyze the common mean and contrast first, then recombine for each instrument. Recover each available reading on the same per-site test bins as the single-site controls and compare also on simultaneous target bins.

Keep two distinct alternatives. Delay the contrast decay to 48 hours without changing the slow common mode, or retain 48-hour common memory while damping the contrast over 12 hours. Report departure from the same-mask control separately from mask effects. Require the exchange component to conserve instantaneous mean to numerical precision. Compare signed contrast error, excess warm/cold degree-hours and days 8–14.

## Evidence and decision

Require the registered seven-day and twelve-hour case to lower the common-mask pooled error and contrast error in each of the two seasons, lower full-site error compared with independent mixed_relax in both seasons and avoid any station/issue or late-lead degradation exceeding 0.1°C. Keep all unpaired support explicit. A lower pooled RMSE alone does not identify exchange.

## Calendar and protection

Study-only Sturgeon 2.1.3 research on the user-designated Proxmox guest, one CPU and 3 GiB. The first 42-day window runs 1 November to 13 December 2016 UTC. The second runs 1 March to 12 April 2017 UTC. No new field sites, 2025, 2026 stations, C97, protected dates, anonymous survey substitutions, model files or release changes. The July 2016 and July 2017 results in the earlier study are already known. Here they supply context only. Keep both new seasons sealed until the primary and alternative calculations are registered and frozen. Use November as first transfer and March as a second frozen transfer. Any additional exploration after unsealing must be labeled.

## Limits

Both gauges are on the slough side. This two-reservoir contrast has no measured capacity, direction of propagation or direct gate velocity. Its decay times are hypotheses. No storage or connection can be inferred from a fit alone.
