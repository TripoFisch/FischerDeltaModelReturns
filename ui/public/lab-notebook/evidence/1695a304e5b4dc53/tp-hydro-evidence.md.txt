# Tom Paine Slough stage, supply and channel evidence

## What is verified

The [DWR station and map check](tp-map.md) puts the Pescadero
gauge TPP near the upstream end of channel 185. [Station
descriptions](tp-hydro-sources.json) and [CDEC datum
history](https://cdec.water.ca.gov/misc/datum_change2006.html)
support NAVD88 feet for TPP, TPI and TPS during this study.
The old conversion numbers in the change history are not another
correction to the 2026 readings. Compare the original channel
185 upstream level with TPP as a **nearby proxy**. Its physical
projection is roughly 20 m downstream and about 12 m off axis.
The [DWR line positions](tp-hydro-shapes.json) put the neighboring
control node 152 nearly 900 m away in plan and 1.376 km downstream
along the modeled channel. A single level applied to both sites
can introduce an artificial common switch.

TPI and TPS are station names for the inside and outside of the
intake. Neither is a gate position sensor. The separation between
the agency sketch, end of 194 and model junction adds uncertainty
to this comparison. The existing 2026 archives use only the inward
direction. The [separate pressure experiment](intake-plan.md)
compares the 194 end and the local TPI projection under distinct
assumptions. The present audit compares measured differences and
the upstream stage that actually commands the modeled withdrawals.

[California DWR's monitoring study](https://www.resources.ca.gov/-/media/DWR-Website/Web-Pages/Programs/State-Water-Project/Operations-And-Maintenance/Files/Bay-Delta/Monitoring-Special-Study/MSS-Final-Report/Attachment_3_MSSModelingAssumptionsDraft_ADA.pdf#page=28)
describes hydraulic and vegetation assumptions. See also [the intake
operation and drawdown limits](https://www.resources.ca.gov/-/media/DWR-Website/Web-Pages/Programs/State-Water-Project/Operations-And-Maintenance/Files/Bay-Delta/Monitoring-Special-Study/MSS-Final-Report/Attachment_3_MSSModelingAssumptionsDraft_ADA.pdf#page=43).
Operating modes inferred in a separate historical study are not
contemporaneous pump records. The [2016 San Joaquin LAFCO municipal
service review](https://www.sjlafco.org/files/01ede9790/final-msr-county-reclamation-districts.pdf#page=198)
describes multiple diversion points, use of siphons and pumps, and
supply by culvert. These help motivate the independent spatial
tests. Neither report proves when the slough actually pumped or how
much water was withdrawn on a specific five-minute record in 2026.

## Source and timing safeguards

CDEC's two public output formats are alternative encodings of a
common instrument. They are not independent gauges. Apply the
[earlier fixed-clock audit](cdec-clock-plan.md), preserve missing
and ambiguous times and require agreement at common instants.
Each [request receipt](tp-hydro-gauges.json) records its URL and
digest. [Paired coverage](tp-hydro-screen.json) excludes one-sided
records and runs of twelve hours with a single value. Do not repair
missing measurements or impute the gate state. Gauge calibration,
bend location, local use, datum drift and representativeness are
all unresolved. A 0.01 ft reporting increment is not a hardware
accuracy rating.

The original six runs use 6,048 modeled steps at five minutes each.
Five starts have 168 h of warm-up and 336 h of verification.
November 19 has 172 h of warm-up and 332 h of verification.
The [demand table](tp-hydro-demand.json) uses only the last 168 h
of spin-up but all verification times. The [full November
receipt](tp-demand-nov19.json) extends the same source time series
48 steps earlier using the start in the actual replay. All 6,000
shared timestamps and inputs are unchanged. No output is moved in
time. Once the operation has been applied, compare the reported
instantaneous command with the time-weighted volume delivered
to transport. They need not sum to precisely the same total.

## Bed evidence

The [2018 survey](https://gis.water.ca.gov/arcgis/rest/services/Elevation/i06_Singlebeam_Bathymetry/FeatureServer/29)
shows a disagreement between geometry and attribute height. Withhold
its absolute elevation. The [2021–22 survey](https://gis.water.ca.gov/arcgis/rest/services/Elevation/i06_Singlebeam_Bathymetry/FeatureServer/57)
has an inconsistent historical field-class label but independent
collection dates and matching vertical values. [Raw checks](tp-bathy-check.json)
quantify the difference. Geometry is projected into EPSG:26910 metres.
The supplied Z attributes are in survey feet. The subsequent
[section](tom-paine-section-plan.md), [bank](tom-paine-banks-plan.md)
and [whole-track tests](tom-paine-tracks-plan.md) address whether
the area is plausible. These heights do not identify intake sill,
pump or operational levels.

The standing controls, stage, geometry, datum and roughness should
each be tested independently before any work to combine them.
All comparisons here use historical conditional runs.
