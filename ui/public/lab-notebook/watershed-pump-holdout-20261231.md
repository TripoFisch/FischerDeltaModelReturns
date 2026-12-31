# A prospective fourteen-day test of canal water at four measured locations

[Sturgeon lab notebook](https://tripofisch.com/sturgeon/lab-notebook/watershed-pump-holdout-20261231.html) · Canal transport · 2026-12-31 · running

Four downstream forecasts are sealed for 336 hours. A stored-water alternative at Banks and two final-channel corrections at Jones are included. The first eligible target is 31 December 07 UTC.

## Question

Do the competing versions and transport alternatives improve measured conductivity and temperature at the two independent pumping projects and two sites along the North Bay Aqueduct?

## Method

Use the 31 December 2026 01:15 UTC archive assembled at 02:23 UTC as an immutable common carrier. Lock the complete forecast vectors, missing support, code and source hashes before 06 UTC. Score only the 336 exact future hours after 06 UTC through 14 January 2027 at 06 UTC. Preserve all earlier issues and calculate this separate private trial only. No future sensor value may be used for initialization.

Include HBP, TRP, BKS and CPP from the public DWR station registry, using the closest modeled segment on each declared route within 500 m. Include the next qualifying segment only as a sensitivity. Use hourly CDEC sensors 100 and 146, rejecting invalid units, times, revisions, missing or flagged data. Keep the first complete vintage at each site and store later revisions separately. Compare a pre-issue persistence value when genuinely captured and no older than twelve hours.

Keep the reference and Sturgeon direct donor forecasts. Include the physically distinct forebay branch at HBP and the two previously registered finite-feeder alternatives at applicable routes. Freeze before reviewing the new historical station comparisons. Compare each estimate on matched times, keeping overall baseline coverage visible. This independent downstream comparison includes each model’s own upstream inputs.

For each station and variable report count, missing hours, RMS error, signed bias and median absolute error, split by forecast day. Require 80 percent of the 336 primary hourly samples and full time elapsed for a single-issue sign check. A candidate should improve overall RMS and absolute bias on both quantities, with lower daily RMS in a majority of days with at least 18 hours. Require compatible results in other issues before promotion. Cluster Barker Slough and Cordelia as a single waterway.

## Measured

Source time, direction coverage, residence time, number of usable samples and matched RMS, signed bias and median absolute error for each quantity. Both weather and trajectory forecast holdouts remain unopened.

## Results

Registered before collecting the new gauges, calculating the transport alternatives or sealing the new issue.

Initial DWR observations were captured at 04:38:03 UTC and the predictions locked at 04:39:57 UTC. At issuance there were zero eligible forecast observations. Rebuilding verified the stored vectors, timestamps and sources. Five offline checks passed.

All four sites have 336 direct predictions per variable for both the DSM2-fed and Sturgeon-fed canal. The forebay at Banks and both delay estimates at Jones cover 336 hours. Neither simple feeder alternative at Barker Slough or Cordelia supplied eligible estimates. A recent persistence control was available only at Banks and Jones.

Both variables had six matches at HBP and four at TRP. BKS and CPP had none. The two HBP locations test the same gauge.

## Physics

The pumping point is an endpoint. A section averaged over a long feeder cannot simultaneously represent water arriving at its downstream end. The alternative estimates transport from the channel midpoint or from the previous junction, then carries the resulting concentration down the built canal. A separate forebay instead has an explicit modeled volume and concentration.

## Prediction

The effect of increasing travel time should be more evident at distant receiving points than at the pump itself. The experiment is informative even if no alternative wins. Protect this forecast and keep all operations on their existing schedule.

## Decision

Hold the sealed controls and alternatives unchanged. Wait for measured evidence through 14 January 2027 at 06 UTC and require repeated issues before considering a model change.

## Limitations

This is an upstream-controlled forecast experiment. A comparison at a downstream station does not establish a whole-basin or whole-model ranking. Sensor position, timing, pumping schedules and residence times are uncertain.

## Reproduction

Use the same privately retained issue as the native field experiment and publish code and aggregate receipts only.

Use the archived 01:15 UTC regional cycle and station receipts. Follow the commands in tools/validation/canal_pump_views_20261231/README.md. Verify the sealed vectors before scoring.

## Record history

- 2026-12-31 · Registered the four 06 UTC prospective controls and local alternatives separately from historical reconstruction.
- 2026-12-31 · Sealed future values, missing support, archived model sources, initial observations and code hashes before reading the parallel four-station historical scores.
- 2026-12-31 · Recorded early observation coverage only. Retain all forecasts as originally sealed.

[Evidence and original files](https://tripofisch.com/sturgeon/lab-notebook/watershed-pump-holdout-20261231.html#evidence) · [Record](https://tripofisch.com/sturgeon/lab-notebook/records/watershed-pump-holdout-20261231.json)
