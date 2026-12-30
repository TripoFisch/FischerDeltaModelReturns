# How close was Delta water temperature to the six thermometers?

[Sturgeon lab notebook](https://tripofisch.com/sturgeon/lab-notebook/delta-temperature-observed-20261230.html) · Bay-Delta water pathways · 2026-12-30 · completed

All 6,571 paired model temperatures were colder than the thermometer. RMS error was 2.17 °C. Holding the previous reading missed by 1.09 °C. Rio Vista was the one site where the replay was closer.

## Question

Where does Sturgeon depart from measured channel temperature, and does it track change better than holding an earlier reading?

## Method

Use the frozen November 19 reconstruction and six named Delta checks on the same times and channels. Keep original receipt time limitations separate from measurement time.

Use the six temperature check locations specified before the test. None supplies an inflow temperature. All six configured channels were also the closest mapped channel to the corresponding station. Offsets from the mapped centerline ranged from 10 to 350 m. Compare points with channel averages, keeping that spatial difference visible.

Pair only identical UTC quarter hours after 12:00 UTC on November 19, 2026 through 08:00 UTC on December 3. Hold the latest thermometer reading by observation time within 25 hours of issue. All six had a reading exactly at issue. All six were stored later.

## Measured

CDEC event sensor 25 supplies water temperature. Verify stored units of degrees Celsius. Screen missing, implausible, flagged and off-clock readings without filling gaps. No stored row in the selected sample failed those checks. Count abrupt opposite jumps as a sensitivity check and retain the original pairs.

Root mean square error (RMSE) gives larger misses extra weight. Report mean signed error, local and pooled RMSE, measured quarters per day and the fraction of squared error explained by the mean error in each station-day. Resample three consecutive lead days at a time to test sensitivity to gaps and neighboring observations.

## Results

Matched 6,571 of 7,968 possible station-quarters over 13 days and 20 hours. Average measured temperature was 12.94 °C. The replay averaged 10.96 °C, a cold bias of 1.98 °C. Every paired reading was colder in the model. No adjacent quarter-hour jump of more than 1 °C immediately reversed by more than 1 °C.

At Rio Vista the model missed by 0.72 °C and holding the earlier reading missed by 1.42 °C. The other five sites favored the earlier reading. Model versus held RMSE was 2.17 versus 1.05 °C at Mallard Island, 2.24 versus 0.69 °C at Beldon Landing, 2.07 versus 1.04 °C at Holland Cut, 2.45 versus 0.93 °C at Old River Highway 4 and 2.64 versus 1.29 °C at Turner Cut.

Giving each site equal weight, mean station RMSE was 2.05 °C versus 1.07 °C for the earlier reading. In the pooled comparison, the replay's extra error ranged from 0.58 to 1.47 °C across the middle 95% of the three-day block resamples.

The network mean error went from 1.08 °C too cold on day one to 2.92 °C too cold in the last partial day. Across the six sites, daily offsets explained 92.1% to 99.9% of squared error. A changing mix of stations across days limits direct comparisons.

## Physics

A consistent cold offset across independent station locations points to shared heat or boundary inputs. A single jump or a channel label cannot plausibly explain the pattern on its own.

## Prediction

The original channel replay beat the earlier reading at one of six locations. It lost by 1.08 °C on the pooled retrospective comparison. Operational accuracy remains unknown.

## Decision

Keep the measurement check locally. Reject this run as evidence of improved forecast accuracy. Investigate weather and heat exchange separately before any decision on a change.

## Limitations

This is one retrospective issue. Weather after issue was held at its previous 25-hour mean. The archive includes measurements and revisions retrieved after issue. Both the reconstructed model and the held-reading baseline therefore lack evidence of real-time availability.

Adjacent observations are correlated. Site-specific instrument calibration, sensor depth effects and uncertainty about how a point represents the whole channel remain unresolved. The resampling range describes this trajectory only.

No corresponding DSM2 temperature series was available in the frozen issue package. No ranking against DSM2 is possible. Neither this replay nor its diagnostics opened the December 27 prospective test.

## Reproduction

Use the November archive and grid hashes in the receipts. Reproduce the checks using the linked instructions, including the six fixed channel IDs and exact supported quarters. The local archive is required for row-level reproduction. The five aggregate checks run without that archive.

## Record history

- 2026-12-30 · Registered sites, clock, control, observation checks and diagnostic restrictions before pairing.
- 2026-12-30 · Matched archived CDEC observations and reviewed station geometry and coverage. Recorded the cold bias and registered a separate weather attribution study.

[Evidence and original files](https://tripofisch.com/sturgeon/lab-notebook/delta-temperature-observed-20261230.html#evidence) · [Record](https://tripofisch.com/sturgeon/lab-notebook/records/delta-temperature-observed-20261230.json)
