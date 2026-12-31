# Does the salt signal arrive before the current turns?

**The current direction matters.** The initial interpretation of the Railroad Cut velocity sign failed. Independent water levels favor reversing the sign when looking for eastward transport toward Middle River. This is a working orientation for one historical campaign. It changes no live inputs. Allowing the front to spread helped relative to a single arrival. The new data also show cases where travel speed alone cannot explain the measured rise.

All error figures here are event-weighted root mean square differences in specific conductance at Middle River in µS/cm. We use the first observation at the start of each event, contemporaneous upstream readings and measured currents during the event. This is a field reconstruction. It cannot establish forecast skill, operational model accuracy, a win over DSM2 or a correction to the gauge.

## Physical question

Earlier work tested a [preferential branch split](../scorecard_20261225/twentyfifth/selection.md), [bank drainage](../scorecard_20261225/twentyseventh/river.md) and [a core and bank pulse](../scorecard_20261225/twentyeighth/pulse.md). In the [two-lane study](../delta_two_lane_20261231/README.md) much of the calculated conductivity contrast in 258 depended on what came in from 259. Even a favorable transfer changed the mixture at the mouth of 144 by less than 1 µS/cm in that particular forecast. We asked a different question here. Can the observed currents identify which water could have reached Middle River during a single tide?

The [DWR barrier campaign, figures 2.2.2-35 and 36](https://cawaterlibrary.net/wp-content/uploads/2024/06/EDB-Effectiveness-Rpt_2021-2022_June2024.pdf#page=115) supplied two velocity measurements in Railroad Cut but only one conductivity sensor, on the north side. Its [figures 2.2.2-41 and 42](https://cawaterlibrary.net/wp-content/uploads/2024/06/EDB-Effectiveness-Rpt_2021-2022_June2024.pdf#page=123) describe salt arriving late on the way east. We knew that explanation and the reported average speeds before designing this study.

* USGS [Railroad Cut](https://waterdata.usgs.gov/monitoring-location/USGS-375622121332201/) provided velocity series 312731 and 312805 in ft/s, discharges 312733 and 312806 in ft³/s, and conductivity 308648. The discharges depend on velocity. They do not constitute an independent check of the sign. USGS [Middle River](https://waterdata.usgs.gov/monitoring-location/USGS-11312676/) supplied conductivity 15246. Only finite observations with the unqualified approval flag A enter. No gap filling. These series reported PST in all windows.
* Projecting gauge locations onto the delivered hydraulic lengths gave 731 m along 259, 1,120 m through 258 to junction 121 and another 214 m on 144. The full route was 2,064 m and the distance to 121 was 1,850 m. The USGS markers fell 97 and 53 m from their respective drawn axes. A site marker is an imperfect proxy for the actual probe. DWR figure 2.2.2-42 gives 7,300 ft or 2,225 m between stations. We test that distance separately.
* Among 4,948 quarter-hours with both lanes moving at least 0.03 m/s in the first four windows, only 3 had opposite signs. The median north discharge share during same-direction movement was 44–46% across the four windows. Having two measured speeds does not resolve a second concentration or a split after the junction.

## The first test failed

We [registered the timing test](plan.md) using the report’s positive-eastward convention. We used USGS native positives as if that were also their convention. A complete event needs two to ten hours from the first to the last qualifying reading, with observed zero or opposing readings on both sides. Paired conductivity and both velocity series must be present throughout. The test includes short excursions that fall shy of a crossing. We fit one bounded dilution fraction per method, equally weighting events in October 1–14 and November 10–23, 2021. All later comparisons kept that fit.

For a plug of water we integrate speed at 15-minute intervals back to the required distance. We read the latest available source at or before departure. Before arrival the estimate stays at the initial Middle River reading. Immediate response uses current upstream conductivity. Fixed speed uses 0.4 ft/s.

The [native positive calculation](positive-comparison.csv) used 53 training tides and 52 later tides. **All travel rules fitted zero dilution.** The resulting error was 21.84 µS/cm, identical to holding the first reading. Immediate response gave 21.08. A clock could indicate a crossing and still convey no predictive signal. Net flow signs also appeared inconsistent with the field campaign. We kept the failure.

## Check pressure before interpreting direction

We then [registered a separate sign check](orientation.md) before looking at the other direction. The field report selected its own positive direction. USGS series headers label the lanes but do not establish the orientation of the published values.

We interpolated water levels on Old River using the mapped western junction latitude between [Bacon Island](https://waterdata.usgs.gov/monitoring-location/USGS-11313405/) and [Byron](https://waterdata.usgs.gov/monitoring-location/USGS-11313315/). We subtracted the eastern Middle River level. We compared changes about that mean with measured acceleration plus quadratic friction, without fitting a lag or using conductivity. The registered resistance calculation uses the model Manning coefficient of 0.0432. The hydraulic radius of 4 m and sensitivities of 2 and 6 m are assumed.

* All eight lane and window correlations at 4 m were between −0.967 and −0.941. More than 99% of potential readings matched in each. The same sign held for both other radii. Native negative speed is the favored eastward orientation for the second test.
* The endpoint check matters. Using only the southern gauge produced correlations from −0.965 to −0.900. Using only Bacon Island produced **opposite** correlations from +0.385 to +0.536. Neither is the actual junction. Tidal propagation along Old River, the approximate interpolation and stage-dependent velocity processing could matter. See [all level comparisons](stage.csv), including acceleration alone.
* The [October 16–18 check](check.json) gave south speed extrema −0.75 and +0.90 ft/s over both 48 and 72 hours. Their asymmetry looks reversed relative to the approximate plot ranges in DWR figure 2.2.2-42. This is a qualitative check of a chart from the same campaign. We did not digitize the plot. Neither test can certify USGS metadata. No live sign is changed.

## Opposite orientation, same timing test

The [native negative test](negative-comparison.csv) had 52 earlier events. One event had a conductivity gap. Four unbounded events were also excluded across all four windows. The later comparison used 53 complete events and 1,224 paired readings. These are different tides from the positive test, so their absolute errors should not be compared head to head.

| Method | Dec 1–14, 2021 | Jan 10–23, 2022 | Both |
| --- | ---: | ---: | ---: |
| Hold initial reading | 30.49 | 15.27 | 23.98 |
| Immediate response | 20.24 | 10.77 | 16.12 |
| Fixed speed | 21.18 | 11.16 | 16.84 |
| Measured north velocity | 13.96 | 10.81 | 12.46 |
| Measured south velocity | 13.24 | 10.46 | 11.91 |
| Mean of the two speeds | 13.44 | 10.61 | 12.08 |
| North velocity only to 121 | 12.57 | 10.47 | 11.55 |
| North velocity, 25% farther | 18.01 | 12.04 | 15.27 |

North velocity covered the mapped distance on 32 of 53 later tides. Median first arrival among crossings was 4 hours. That rule improved on holding the initial reading in 32 events and tied it in the other 21. The [pooled two-day bootstrap](negative-summary.json) placed the RMS difference versus fixed speed at 3.25–5.56 µS/cm in its favor. Yet it **failed** the full requirement by trailing immediate response by 0.04 µS/cm in January. The southern and shorter clocks also did better overall. These data cannot identify a unique lane.

## Does allowing a front to spread help?

We [registered a third test](front.md) before retrieving **two more disjoint periods**. The fit still uses only October and November 2021. It does not use earlier validation tides. These are additional dates from the same campaign. Dependence between successive tides, weather and the emergency barrier conditions limits generalization.

A pulse can spread before its center reaches a gauge. We used the [Ogata–Banks step response and superposition](https://pubs.usgs.gov/of/1989/0056/report.pdf#page=46) as a simplified transport experiment. Assuming diffusivity is a length times speed lets accumulated forward travel replace time. The mapped dispersion lengths of 18.3 m in the canal and 344.1 m on 144 give a distance-weighted effective length of 52.09 m. The full front uses the northern velocity and a single earlier fit of 0.804. This is a diagnostic kernel. It neglects intermediate branches, pre-existing gradients and motion across reversals.

We used 26 complete tides in December and 18 in the second period, with 1,009 matched readings. One duration failure and two unbounded events were excluded. The separate south-front calculation sets 21 contrary south velocities to zero during the chosen tides. The southern plug uses signed velocity.

| Rule | Dec 15–28, 2021 | Jan 24–Feb 2, 2022 | Both |
| --- | ---: | ---: | ---: |
| Hold the initial reading | 34.05 | 8.37 | 26.71 |
| Immediate response | 26.63 | 5.84 | 20.81 |
| Fixed speed, single arrival | 29.14 | 6.44 | 22.78 |
| Measured north, single arrival | 23.86 | 6.21 | 18.76 |
| Measured north, single arrival at 121 | 23.01 | 5.96 | 18.10 |
| Measured north, spread | 22.37 | 5.82 | 17.60 |
| Fixed speed, spread | 26.95 | 5.78 | 21.04 |
| Measured north, spread to 121 | 22.19 | 5.75 | 17.45 |
| Measured south, spread | 22.22 | 5.76 | 17.48 |
| Measured north, spread with source frozen at onset | 36.19 | 6.41 | 28.12 |
| Measured north, spread and one common pulse amplitude | 10.70 | 19.56 | 14.97 |

* Allowing a spread reduced pooled error by 1.17 µS/cm against a single northern arrival. The paired 95% interval was 0.89–1.47. The difference against the short plug was 0.50, with interval 0.10–0.90. The full rule improved on holding the initial reading in 39 of 44 tides. But the fixed-speed spread won the second period by 0.038. **The registered comparison failed.**
* The north-front estimate was low by 10.77 µS/cm on average. Both a shorter route and the southern current slightly improved the combined score, with intervals spanning zero. The campaign distance of 7,300 ft gave 18.08. An immediate response beat the north front on 20 tides. A unique speed or route is not identified.
* Updating the incoming conductivity improved over freezing it at onset in both periods. But the simple clock that applied the same 62.62 µS/cm pulse to each tide did much better in December and much worse in the second period. It has no physical source budget and its scale was learned from the earlier tides. **We cannot isolate a stable source rule.** See [the complete comparisons](front-negative.csv) and [coefficients and counts](front.json).
* The [opposite direction](front-positive.csv) had 45 different tides. Its fitted travel estimates again collapsed to persistence. Comparing both signs on the same northern event would force the opposing plug to stay at the initial value by construction. The matched hold control already measures that case. A valid test of a physical direction requires independent information.

All intervals compare identical tides and use two-day blocks within each period, with 2,000 paired resamples. These are conditional measures of variability. They omit uncertainty in the fit, gauge offsets and path. They do not correct for multiple tests.

## Is there enough salt in the measured water?

We [specified an exploratory bound](envelope.md) after seeing the scores. Suppose that, at reversal, every parcel in the corridor starts at the first Middle River conductivity. Let arbitrary amounts of northern Railroad Cut water mix in with no limit on travel speed. At any time a linear mixture must stay within the range of those readings so far. We compared **every** later reading during the selected tides against that permissive range.

In the initial training periods the largest excess was 6 µS/cm. In December 15–28, 2021 it reached 32. Middle River exceeded the upper bound on 17 of 26 tides in those two weeks. Sixteen tides had at least three consecutive high readings. Giving both instruments ±5 µS/cm still left 16 tides with an excess. With ±2% on each, 8 remained. With ±5%, none remained. No late January tide exceeded the ±5 µS/cm screen. These deliberately generous adjustments at every reading are sensitivity tests. We do not know the true sensor biases.

On the 40 final tides with complete preceding histories, 16 still exceeded the ±5 µS/cm bound at least once. Allowing all later Railroad Cut readings in the same tide, even those in the future, also left 16. Allowing the previous 12.5 hours of Railroad Cut water left 13 and 25 hours left 12. Admitting earlier readings at both stations over 25 hours left **3**. These are [necessary feasibility checks](envelope.csv). They favor any wider set of possible mixtures. They cannot identify the actual water or establish a storage mechanism.

**Next test.** Measure the southern concentration, verify both velocity conventions and locate the active probes relative to the junction. Test the carryover of earlier water across reversals with a conserved tracer budget and independent, matched readings. The observed increases could reflect lateral water, water retained on site, an unsampled pulse, a sensor offset or a poor linear proxy. Changing the speed alone cannot fix a missing endmember under the stated assumptions. Do not transplant this historical fit into the solver.

## Reproduction

[The source manifest](sources.json) records all 11 public USGS queries, retrieval sizes, byte digests and digests of the data rows excluding dynamic comments. The [three-channel extract](paths.json) retains the route and parameters for this experiment, keyed to the parent geometry digest. No forecast time series or web service is needed for the tests. The route and output checksums reproduced with the extract and the full input.

We used Python 3.13.5, NumPy 2.5.5, SciPy 1.18.1, pyproj 3.8.0 and Shapely 2.2.0. Run the 12 [checks](checks.py) with pytest from this folder. To repeat the entire analysis, use curl for the optional fetch or supply the original USGS RDB files in the input directory. The [USGS legacy web service is being retired](https://waterdata.usgs.gov/blog/api-waterservices-decom/). A network failure or revised historical series requires separate review. Do not replace the committed hashes. Use new output directories.

```sh
python -m pytest -q checks.py
python retrieve.py /tmp/railroad-usgs
python direction.py /tmp/railroad-usgs paths.json /tmp/railroad-timing
python front.py /tmp/railroad-usgs paths.json /tmp/railroad-front
python envelope.py /tmp/railroad-usgs /tmp/railroad-bounds
```

The first analysis writes its results below positive and negative subdirectories. Their names are prefixes in this archive. In event files, start indices count 15-minute intervals from the beginning of each period and day counts start at zero. A positive bias means the estimate was too high. For the front comparisons a positive delta favors the distributed northern rule. In the bounds, the paired rows require 25 complete preceding hours at both stations. Event data are summaries and losses, without raw sensor histories.
