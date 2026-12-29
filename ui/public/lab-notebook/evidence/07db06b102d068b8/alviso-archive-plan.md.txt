# Can we observe the water exchanged with the Alviso A8 ponds?

The compiled water mask drops most of a mapped South Bay pond complex. Which independent observations can actually tell us how it exchanges water?

## Design

Use [USGS Scientific Investigations Report 2022–5013](https://pubs.usgs.gov/sir/2022/5113/sir20225013.pdf), especially figures 41, 43, 44 and table 7. The paper describes 15 minute stage and current measurements with derived discharge, faults, asymmetric exchange and July 2016 with five bays open versus July 2017 with eight bays open. Negative discharge at A8 enters the ponds. This is background, and the published summary and plot shapes are known. The two sides of a control need different pressure sensors. Both USGS instruments are on the slough side.

Compare the station outside the structure at the feeder channel (372525121584701, near-bed sensor 0.4 m above the bed) and middle Alviso Slough (11169750, near-bed sensor 0.46 m above the bed). Inventory two 12 hour segments in July, one per year per site via the public USGS continuous records service. Then request at most four common series for both years, 1 July through 12 August 00:00 UTC. Prefer paired discharge and stage at the feeder, then stage on the main stem and a water-quality indicator at the feeder. If hydraulic quantities are unavailable, prioritize paired dissolved oxygen, salinity or specific conductance, then water temperature and measured turbidity. No later searches through unscored dates. Preserve units, flags, timestamps, holes and hashes, and do not treat a service gap as a dry channel.

Identify open-bay counts from dated sources. Confirm stage reference, sensor height, agency status, unit, clock and discharge support separately. Preserve actual UTC timestamps. Match readings within 90 seconds of a 15 minute bin without interpolation. Carry an independent raw-clock and data-quality sensitivity. Require unique records at each scored time. Do not assume an isolated measurement miss means a sensor failed. Reserve all 2017 values for frozen out-of-year transfer after a 2016 development run.

## Evidence and decision

Use agency-approved records with clean flags on the primary support. Require at least 80% coverage in a 14 day interval for primary analysis. Track all missing or unsupported observations. If no gate flow archive is returned, retain the published flux accounting as a constraint and make no direct discharge skill claim.

## Calendar and protection

Sturgeon 2.1.3. Use the isolated local Proxmox guest, one CPU and 3 GiB. Read only public historical 2016–17 measurements and agency documents in this study. Remote data collection is limited to 12 scoped HTTPS calls to USGS within 10:55–11:25 UTC on 29 December 2026, separated by at least 8 seconds, stopping on any quota indication, and at most one public USGS synthesis report. Numeric processing is offline. Keep originals private, and never use 2025, C97, protected data, operational state, website or production resources.

## Limits

The historical station outside the A8 gates does not observe total pond exchange. Other inlets exist and their operating schedule matters. Do not infer a historical sill level from the planning report or present-day A5 or A7 operation from the 2016 or 2017 test.
