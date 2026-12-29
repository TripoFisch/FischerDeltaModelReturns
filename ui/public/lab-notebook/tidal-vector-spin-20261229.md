# Does a persistent sideways circulation distinguish the two halves of a tidal reversal?

[Sturgeon lab notebook](https://tripofisch.com/sturgeon/lab-notebook/tidal-vector-spin-20261229.html) · Bay-Delta water pathways · 2026-12-29 · completed

A signed turn term lowered velocity error at every instrument. It also raised the number of false calls, especially in the six later surveys.

## Question

The velocity and its quadrature can supply a signed turning area even when the along-channel velocity alone is ambiguous.

## Method

Using only the two historical tidal fits, add a signed area from the determinant of the horizontal current and its quadrature. Multiply this area by the quarter-turned velocity and compare adding the analogous quarter-turned quadrature. Use the invariant vector taper and report rank, conditioning and rotation closure. Do not estimate a free lag or tune a station.

## Measured

Reproduce all primary unweighted and shared slack two-clock scores before comparing. Primary reference is the shared slack forecast. To advance require lower mean paired 14-day RMS error, no worse last day and both directional missed-turn penalties, no single instrument over 5% worse, no fewer correct signed oppositions and no additional false alarms at 2 cm/s, separately in the original 14 and the later six. Show holding where available. Report changes to full vector error against the component-wise fit, sensitivity at 1 and 4 cm/s, adjacent support, axis and bin choice where supported. Do not promote on development data.

## Results

At the 14 earlier instruments, mean 14-day error fell from 10.076 to 9.716 cm/s. The six later instruments improved from 7.384 to 7.288 cm/s. Holding the last measured profile gave 91.27 and 75.67 cm/s. Neither additional input nor another control observation was used during the forecast.

All 20 improvements persisted for each 10-degree heading change and for the narrower inner depth range. The later group recovered 301 of 1,048 signed opposing flows instead of 277. It also made 256 false calls instead of 203. The earlier group went from 582 to 623 of 1,425 with 526 instead of 509 false alarms.

Adding the rotated quadrature increased correct calls in the later group to 328. It found 309 of 941 sustained events, up from 265. At 4 cm/s false alarms rose from 115 to 147 and the primary ebb penalty rose from 9.76 to 10.41 minutes.

## Physics

The signed area distinguishes a rotating tide from flow that simply moves back and forth on one line. Its predictive effect survived changes in angle and bin selection.

## Prediction

Mean velocity improved in many related comparisons. More false alarms and timing errors prevent a claim that the layers reliably reverse at the right times.

## Decision

Keep the rotating fit for an independent test. Do not promote. Examine the force near slack, actual tidal acceleration and separate daily and twice-daily rotations.

## Limitations

Development only. Reuse the same 20 opened NOAA survey clocks in cadence, current-transfer and projected-tide. Use 28 days preceding each issue to predict 14 days. Recover both components before averaging the same supported depth bins, no invented cross-channel current at USGS or the 27 seasonal issues without equivalent input. No DSM2 match for these vectors. Hold targets out of fits, no weather beyond issue, no new survey targets. This predicts sampled currents, not a water or salt balance. Opposing layers refer to different signs along the documented flood axis. Sensor rotation, missed bins and low speeds matter.

## Reproduction

Use the study guide and pinned inputs. Preserve the case clocks, station exclusions and earlier controls. Recreate intermediate arrays in separate private scratch.

## Record history

- 2026-12-29 · Registered the method and acceptance tests before looking at its results.
- 2026-12-29 · Recorded the results and the decision. No deployed settings changed.

[Evidence and original files](https://tripofisch.com/sturgeon/lab-notebook/tidal-vector-spin-20261229.html#evidence) · [Record](https://tripofisch.com/sturgeon/lab-notebook/records/tidal-vector-spin-20261229.json)
