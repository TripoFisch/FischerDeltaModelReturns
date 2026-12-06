# Columbia outflow, bar waves and fishing habitat

Scope agreed 6 December 2026 UTC. This is a staged implementation plan and
source review; no new coastal, wave or fish prediction has been validated.
The immediate regional drawing/domain repairs and Bay transport controls
continue alongside this program.

Tracking: [nearshore and bar waves #263](https://github.com/TripoFisch/FischerDeltaModelReturns/issues/263)
and [Columbia fishing #264](https://github.com/TripoFisch/FischerDeltaModelReturns/issues/264).

## Build on the existing model

The Columbia network already receives Cowlitz, Lewis, Sandy and Clackamas
inflows at their mouths. These are not individually routed upstream channels.
Side-water geometry, gauge-to-mouth travel times and trustworthy sections remain
under [#218](https://github.com/TripoFisch/FischerDeltaModelReturns/issues/218).
Adding a shoreline to the display does not establish hydraulic connectivity,
exchange, flood storage or fish access.

Reuse the same conservative interface design as the
[Bay–Gate–coast experiment](gate-strait-coast.md): remaining estuary ↔ mouth/bar
domain ↔ regional coastal domain. Declare ownership, cuts, vertical/lateral
support, coordinates, datums, storage and signed exchanges before joining them.
Retain plume water and pollutants after they cross the mouth so that return
and alongshore transport remain possible. Offshore distance must be tested
for boundary sensitivity rather than chosen only to fit the screen.

The current NOAA comparator is **SSCOFS**, not retired CREOFS. NOAA documents
three-dimensional currents, level, temperature and salinity through 72 hours,
including the offshore Columbia subdomain. Our existing region reads station
comparisons, while full fields remain the work of
[#215](https://github.com/TripoFisch/FischerDeltaModelReturns/issues/215).
Use a bounded spatial/time subset first; do not fetch every full-domain hour.
SSCOFS fields are a model baseline and possible boundary source, not independent
observations. [NOAA SSCOFS](https://tidesandcurrents.noaa.gov/ofs/sscofs/sscofs.html).

## Sources worth admitting first

| Source | Intended role | Intake still required |
| --- | --- | --- |
| SSCOFS Columbia/offshore full fields | Raw comparator; layered coastal boundary and initial-state candidate | Current endpoint/subset performance, issue times, vertical interfaces, coordinate and datum conventions, missing masks, assimilation dependence |
| Clatsop Spit CDIP 162 / NDBC 46243 | Wave height, period, direction and spectral validation near the mouth | Retrieve native files and QC; establish instrument position, timestamp support and usable deployment intervals. A listed current-data link is not proof of usable currents. |
| NDBC 46029 and Astoria Canyon 46248 | Offshore forcing/validation candidates farther from the bar | Verify current deployment, wave products and coverage before selection |
| USACE Portland hydrographic surveys | Dated mouth, channel and side-channel bed geometry | Read each survey's own horizontal/vertical datum, units, epoch and coverage; distinguish CRD, tidal datums and metric model levels |
| NOAA PORTS, USGS and historical estuary observations | Stage, current, temperature, salinity and discharge checks | Match location, depth and averaging; retain missing and bad-quality intervals |
| UW Columbia Basin Research DART | Species/run timing, passage, temperature and river-environment covariates | Preserve observation/report availability; dam counts do not locate fish in the estuary |
| WDFW/ODFW creel and catch reports, including Buoy 10 | Catch/effort and seasonal baseline for a later fishing product | Sampling coverage, effort units, released/kept counts, regulation changes and reporting delay |

Primary entry points: [Clatsop Spit products](https://www.ndbc.noaa.gov/station_realtime.php?station=46243),
[USACE surveys](https://hydrosurvey.nwp.usace.army.mil/_hydrosurveys.asp),
[DART inventory and tools](https://www.cbr.washington.edu/dart),
[WDFW creel reports](https://wdfw.wa.gov/fishing/reports/creel),
[weekly Columbia/tributary report methods](https://wdfw.wa.gov/fishing/reports/creel/southwest).
These pages were reviewed; this note does not claim that their complete native
datasets have been downloaded, quality checked or joined to our model.

## Bar-wave experiment

A wave-height layer needs wave physics, not a scalar function of tidal speed.
The first candidate is a spectral wave model such as SWAN driven by incoming
directional spectra, wind, surveyed depth, water level and spatial currents.
Compare it with an otherwise identical run with current coupling disabled.
Initially diagnose one-way current effects; add reciprocal wave forcing only
under an explicit momentum/exchange contract. Resolve bar bathymetry, jetties,
shoaling, refraction, breaking and current opposition before interpreting
small-scale detail.

This choice has direct Columbia precedent: Akan et al. (2017) coupled ROMS
and SWAN and compared against the 2005 USACE Mega-Transect observations.
They report current-dependent wave amplification at the entrance and plume
front, and wave effects on plume position. That motivates the experiment; it
does not transfer their coefficients or validation scores to our model.
[Study and primary abstract](https://repository.library.noaa.gov/view/noaa/71305).

Freeze a first retrospective cohort with ebb, flood and slack, contrasting
river discharge and wave conditions. Check data availability before selecting
dates. Keep whole events for evaluation. Compare the raw offshore wave source,
no-current wave baseline and coupled candidate on identical support: significant
wave height, peak/energy period, direction, spectra and tidal-phase error.
Separate errors at buoy locations from unobserved bar-wide detail. Evaluate
plume salinity/current structure and return transport independently. Admit a
later forecast only with archived inputs available at each forecast origin.

Display significant wave height in metres with period, direction and provenance.
It is not the maximum individual wave or a bar-crossing decision. Begin with
short leads supported by actual weather/ocean inputs; no terminal hold becomes
a verified fourteen-day wave forecast.

## Fishing and habitat experiment

Reuse the existing `sturgeon-forecast` plugin, `fdmr_runner.fishing`, regional
`fishing.toml` and published `fishing.json` interface. The Bay's source and
validation work remains tracked in
[#147](https://github.com/TripoFisch/FischerDeltaModelReturns/issues/147) and
[#183](https://github.com/TripoFisch/FischerDeltaModelReturns/issues/183).
Columbia needs its own species evidence and validation; Bay salinity/season
coefficients must not be transplanted. No outside data-request messages are
authorized or needed for this initial public-source intake.

Start with separate species and life stages: adult Chinook/coho migration,
steelhead, and white sturgeon habitat have different controls. First inventory
which salinity, temperature, depth, current, dissolved oxygen, turbidity and
bed/substrate fields are supported. Missing oxygen, prey or substrate must not
become an assumed favorable value. Add those fields through measured benefit,
not a generic score that calls every waterbody suitable.

Deliver three separate quantities where evidence permits:

1. Habitat suitability based on sourced species/life-stage responses.
2. Seasonal presence informed by run timing and observed passage/catch.
3. Catch per unit effort, only after an independently scored relationship to
   catch/effort data exists.

Habitat suitability is not hunger, abundance or bite probability. WDFW's weekly
reports describe interviews at selected access sites, not a complete census.
Fishing effort, regulations, gear, access, targeting and harvest affect catch
independently of water conditions. DART passage near a dam is a regional timing
signal, not a pixel-level fish observation.

Freeze whole years/events and reaches for evaluation. Compare against season/run
timing alone, recent catch per effort, and a temperature-only baseline before
adding flow, salinity or plume features. Retain failed species/reaches and
uncertainty. Keep applicable fishing-rule links separate and current; suitability
does not imply that fishing or retention is open.

## Deliverables and order

1. Repair mapped support and show unmodeled tributaries/backwaters distinctly.
2. Admit bounded SSCOFS fields and independent mouth/nearshore observations;
   publish the same station/phase contest for our model and raw NOAA fields.
3. Build the owned estuary–mouth–coast join and test budgets, plume travel,
   vertical/lateral structure, return and numerical refinement.
4. Run the frozen bar-wave experiment; publish improvement and harms by event.
5. Publish the first species habitat layer with sourced features and a held-out
   baseline contest. Add catch guidance only when its own scores support it.

The numerical transport and coupling work is shared with the Bay. Regional
geometry, bathymetry, forcing and species responses remain regional data.
