# Can we observe the water exchanged with the Alviso A8 ponds?

[Sturgeon lab notebook](https://tripofisch.com/sturgeon/lab-notebook/alviso-archive-20261229.html) · Bay and coastal interfaces · 2026-12-29 · completed

The public archive has local water-quality readings, but no matching discharge time series to verify exchange through the gates.

## Question

The compiled water mask drops most of a mapped South Bay pond complex. Which independent observations can actually tell us how it exchanges water?

## Method

Use [USGS Scientific Investigations Report 2022–5013](https://pubs.usgs.gov/sir/2022/5113/sir20225013.pdf), especially figures 41, 43, 44 and table 7. The paper describes 15 minute stage and current measurements with derived discharge, faults, asymmetric exchange and July 2016 with five bays open versus July 2017 with eight bays open. Negative discharge at A8 enters the ponds. This is background, and the published summary and plot shapes are known. The two sides of a control need different pressure sensors. Both USGS instruments are on the slough side.

Compare the station outside the structure at the feeder channel (372525121584701, near-bed sensor 0.4 m above the bed) and middle Alviso Slough (11169750, near-bed sensor 0.46 m above the bed). Inventory two 12 hour segments in July, one per year per site via the public USGS continuous records service. Then request at most four common series for both years, 1 July through 12 August 00:00 UTC. Prefer paired discharge and stage at the feeder, then stage on the main stem and a water-quality indicator at the feeder. If hydraulic quantities are unavailable, prioritize paired dissolved oxygen, salinity or specific conductance, then water temperature and measured turbidity. No later searches through unscored dates. Preserve units, flags, timestamps, holes and hashes, and do not treat a service gap as a dry channel.

Identify open-bay counts from dated sources. Confirm stage reference, sensor height, agency status, unit, clock and discharge support separately. Preserve actual UTC timestamps. Match readings within 90 seconds of a 15 minute bin without interpolation. Carry an independent raw-clock and data-quality sensitivity. Require unique records at each scored time. Do not assume an isolated measurement miss means a sensor failed. Reserve all 2017 values for frozen out-of-year transfer after a 2016 development run.

## Measured

Use agency-approved records with clean flags on the primary support. Require at least 80% coverage in a 14 day interval for primary analysis. Track all missing or unsupported observations. If no gate flow archive is returned, retain the published flux accounting as a constraint and make no direct discharge skill claim.

## Results

The four half-day inventories returned 0 and 144 feeder records and 192 and 48 slough records in 2016 and 2017. Both full 42-day feeder discharge queries returned zero rows.

The USGS report places the near-bed probes on the same side of the structure. It describes five open bays in July 2016 and eight in July 2017. The correct publication is USGS SIR 2022–5113. The early plan followed the inconsistent filename.

## Physics

A feeder gauge and a slough gauge cannot supply the pressure difference across the control. The operating history gives geometric context.

## Prediction

A missing service response establishes no direct flow score.

## Decision

Keep the observed measurement sites separate and require the gate-side stage, opening history and flow record before testing a discharge law.

## Limitations

The historical station outside the A8 gates does not observe total pond exchange. Other inlets exist and their operating schedule matters. Do not infer a historical sill level from the planning report or present-day A5 or A7 operation from the 2016 or 2017 test.

A physical model test cannot authorize an operational change. No deployment.

## Reproduction

Run quickcheck.py for the compact numerical audit, then use the linked replay guide for the complete computation. The input index distinguishes historical publications, station files and code identities.

## Record history

- 2026-12-29 · Registered hypotheses, calendar and acceptance rules before the calculation.
- 2026-12-29 · Keep the observed measurement sites separate and require the gate-side stage, opening history and flow record before testing a discharge law.

[Evidence and original files](https://tripofisch.com/sturgeon/lab-notebook/alviso-archive-20261229.html#evidence) · [Record](https://tripofisch.com/sturgeon/lab-notebook/records/alviso-archive-20261229.json)
