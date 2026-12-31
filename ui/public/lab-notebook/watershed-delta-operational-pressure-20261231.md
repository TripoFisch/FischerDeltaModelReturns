# Can one real weather cycle improve the tide on new dates and distant coasts?

[Sturgeon lab notebook](https://tripofisch.com/sturgeon/lab-notebook/watershed-delta-operational-pressure-20261231.html) · Weather pressure verification on untouched windows · 2026-12-31 · completed

Pressure reduced average 14-day Martinez level error from 11.07 to 10.46 cm. The improvement came mostly in the first week. Only four of eight complete starts improved. The transfer to Toke Point worsened.

## Question

Does the direct barometric correction transfer when each forecast uses pressure from one demonstrably earlier operational run without a single imputed weather value?

## Method

Use the 16th of December 2024, January 2025 and March through December 2025 at 12:00 UTC. These twelve 14-day target windows do not overlap the earlier 2025 first-of-month comparison. February 16 is excluded because its window would overlap March 1. Keep the forecast registration, pressure formula and station assignments fixed. Repeat at Martinez, Port Chicago, Richmond, San Francisco, Seattle and Toke Point in Willapa Bay. Astoria lacks a listed pressure instrument and is a deliberate unsupported case.

Use only the same date’s 00 UTC ECMWF IFS operational forecast on the 0.25 degree grid. Require the original catalog and raw pressure record for every lead, HTTP modification timestamps by 12 UTC, operational forecast identifiers and exact GRIB reference time, valid time, sea-level pressure, units, regular earth grid and a single nearest grid point within 40 km. Reject a cycle with an absent or unsupported pressure message. Never splice, interpolate, assimilate or replace forecast pressure. Only numerical values at native output times count.

Take every three-hour pressure from lead 12 through 144 and every six-hour pressure thereafter through 348, including the cutoff. Score only the 78 strictly future instants. Weight each by the represented three or six hours. Also report equal-weight six-hour comparisons. Require 80% supported target hours and at least 24 valid readings for the whole trial. Require 80% supported hours and at least six readings for day one. Preserve exact masks within each comparison. Estimate the principal lunar semidiurnal tide amplitude and timing separately on the mixed three/six-hour sample using the previously fixed four-constituent fit and common validity.

Form the existing seven-day tide control from earlier CDEC Martinez levels or local NOAA measurements at the companion stations and their astronomical tide. Require simultaneous valid cutoff levels and pressure. Use only actual earlier pressure observations. Retain the previous density and gravity. The direct equilibrium correction is primary. Keep a six-hour delayed response as a second, independently labelled arm, applied recursively over each native interval without inventing an intermediate weather value. No new fitted coefficients, data assimilation or date-specific rule.

Freeze the weather, earlier inputs and candidate before acquiring the corresponding verification files. Never feed future water or pressure observations into the predictor. Classify a large pressure movement by a forecast change of at least eight hectopascals over any complete 24 hours in the first 72 hours. Report observed pressure-change groups separately and distinguish this pressure proxy from a verified storm. Compare first-day, week-one, week-two and full RMS. Retain the original meteorology source and vintage limitations separately from revised gauge data.

The original screen requires at least nine full Martinez starts, more than half better, lower full mean and no more than five percent first-day harm. Require improvement at two or more of the three companion Bay gauges. Report transfer at each outside gauge with at least nine starts. Check both pressure groups, worst misses, tide shape and timing, stale or incomplete forcing, malformed clocks, failed provider, missing observations, and signed-stage shift invariance before considering an isolated candidate. The original operational pressure records and source clocks do not establish original delivery of later-retrieved gauge inputs. No public win or direct competitor claim.

## Measured

Native forecast pressure support, unreconstructed hourly leads, timing, signed amplitude and mean stage errors by pressure condition, paired geographical transfer, guard behavior.

## Results

All 12 original ECMWF operational cycles supplied every native pressure time. Of 72 possible site-start pairs, 57 had adequate earlier gauge support. Eight Martinez windows had complete verification. Seattle had no eligible pressure cutoff.

Martinez direct and six-hour delayed responses lowered mean 14-day RMS from 11.07 to 10.46 and 10.41 cm. Each improved four starts. First-week direct RMS fell from 11.07 to 9.99 cm across nine starts. Second-week direct error increased from 10.26 to 10.29 cm over eight starts.

Only one Martinez pressure forecast changed by at least eight hectopascals over a day in the first 72 hours. Its water-level RMS fell from 13.20 to 9.76 cm. Two measured events qualified. Direct treatment changed absolute lunar semidiurnal timing error from 8.26 to 8.18 minutes, amplitude from 1.93 to 1.92 cm and absolute bias from 5.59 to 4.69 cm.

Port Chicago improved from 9.75 to 8.93 cm, Richmond from 7.54 to 7.04 and San Francisco from 6.54 to 5.80. At Toke Point, the direct treatment increased error from 13.64 to 13.95 cm. Its average absolute bias rose from 5.98 to 8.44 cm even though its centred error decreased.

All 25 fallback tests retained the existing control. Six invalid pressure catalogues were rejected. No older input received after its cutoff could qualify as an operational issue.

## Physics

An atmospheric pressure anomaly changes the weight carried by the water surface. It should affect the background level more than the harmonic phase. In a confined estuary, pressure response can be offset by storage and wind. Distant gauges test whether the same response is portable.

## Prediction

The direct response should improve water-level error more during rapid pressure changes. Improvement confined to a single coast, timing window or gauge is not sufficient. Signed stage and boundary continuity must survive.

## Decision

Hold both treatments. The historical pressure source passed, but Martinez missed the nine-start threshold and majority requirement. Toke Point also failed to transfer. Test the reference level and second-week response on independent dates before any change.

## Limitations

Original GRIB object dates show when a forecast object existed, but actual local receipt and historical gauge delivery remain separate. An eight-hectopascal change is an experimental pressure contrast. It is not a storm warning. Forecast dates and station errors can be correlated.

## Reproduction

Preserve issue hashes and exact pressure response transforms, stage and pressure target masks and native timestamps. Do not replace missing provider data.

## Record history

- 2026-12-31 · Registered pressure and tide contrasts, exact dates, model cycle, geographic controls, failure handling and release restrictions before retrieving any new scored forecast or stage values.
- 2026-12-31 · Arithmetic correction before acquiring verification series. The already specified lead sequence has 45 three-hour times including the cutoff and 34 six-hour times. That gives 78 future instants covering 336 hours. No date, forecast, sampling grid or scoring threshold changed.
- 2026-12-31 · The AWS public replica initially supplied 196 raw pressure records before service slowdowns blocked further retrieval. Use the ECMWF-listed public Google Cloud mirror for the same archived operational messages. For any date spanning replicas, require a byte-identical overlapping pressure GRIB record. Keep original source timestamps separate. If any source fails, mark that date unavailable. No changes to clocks, forecast, dates or scoring.
- 2026-12-31 · Sealed all 12 native cycles and the earlier eligible station forecasts at 08:41:10 UTC, copied and checked the digest independently, then acquired verification observations in a separate target directory. Retained missing windows and both failed geographic transfers.

[Evidence and original files](https://tripofisch.com/sturgeon/lab-notebook/watershed-delta-operational-pressure-20261231.html#evidence) · [Record](https://tripofisch.com/sturgeon/lab-notebook/records/watershed-delta-operational-pressure-20261231.json)
