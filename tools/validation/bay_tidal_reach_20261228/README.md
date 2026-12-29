# Can a station tell us which part of the Delta model to fix?

December 28, 2026. Local research on Sturgeon 2.1.3. All forecasts here are historical development replays. All errors on salt refer to specific conductance, an electrical measurement that rises with dissolved ions. Conductivity is not a direct chloride measurement.

## Research decision

Keep the calibration allowance in [research_start.py](research_start.py) as the next local Delta restart. Use it once on an uncorrected state with the 25-hour pre-issue history. The normal paired update takes priority. When it cannot run, Holland Cut and Victoria Canal must both pass the existing checks and agree on which way to adjust the starting conductivity. Reduce each discrepancy by the field-check allowance, then use the smaller shared amount. Apply the existing distance tapers on connected reaches, without double counting, and book the initial change in salt proxy inventory. There is no synthetic Highway 4 reading.

The change improved 72 station runs, worsened 19 and left 142 effectively unchanged. Across all 233 the mean paired error fell **0.76%**. The median change was zero. On the three dates when the correction ran, median errors fell 7.58% at Bacon Island and 6.05% at Middle River. The average gain was 0.88% across all 48 starts at excluded stations. The second-week mean across all sites improved by 0.47%. Holding the last reading still wins most comparisons. Sturgeon moved from 95 to 96 wins out of 231.

The [comparison tables](matched.md) cover every station, lead band, supported discharge comparison and starting bias trial. This is a local research setting. Production and all published forecasts are unchanged.

## What we tested

We used the same six 2026 starts as the earlier western Delta study. The horizons are 14 days from August 19, September 3, October 3 and 18, and November 2, and 332 hours from November 19. We paired every available quarter hour at 43 stations. Eight stations including Bacon Island, Middle River and Emmaton were kept out of the starting corrections. They are useful geographic checks. We have seen these dates before, so they cannot establish skill on a fresh season.

Our main number gives every qualifying station and start equal weight. For each, we calculate the root mean square error (RMSE) over the same available readings for both runs. Then we average the percentage changes in those errors. A negative change means improvement. This is a network comparison, not a percentage of salt measured correctly. The median change can remain zero when most forecasts stay identical. Mean absolute error (MAE) and signed bias accompany RMSE in the data. A station needs at least 24 observations in the interval being scored. A separate comparison holds a reading taken within six hours of issue constant. That comparison has a smaller denominator.

The score covers Delta channels affected by these changes. It does not estimate the accuracy of every tributary, fish habitat, or the entire ocean. The water calculations use Sturgeon's own expanded hydraulics. The historic transport initialization and forcing still involve archived project inputs. There is no aligned DSM2 conductivity forecast here.

## What the gauges can and cannot tell us

We found 295,561 paired conductivity readings and 50,503 empty station quarter-hours. Some gaps can reflect reporting cadence. The frozen data stores contain no quality labels on those readings. A null label means unknown. All of the inspected 72-hour histories were fetched into the archive after their issue times. We stopped the input record at each issue, but cannot establish exactly what had reached an operator live. The earlier conditional replays can also use subsequently reconstructed boundary forcing.

A single rise and immediate fall can be a bad sample or a real narrow pulse. We kept every matched reading in the primary comparison. We separately flagged opposing steps larger than six robust first-difference scales when the two neighbors agree within two scales. We also flagged runs of exactly equal values spanning four hours. The scale is 1.4826 times the median absolute deviation, with a numerical floor. Rounding makes these tests particularly sensitive in quiet water. These are screening counts, not a count of hardware failures. Gaps never create crossings. We followed the separation between detection and investigation in [California DWR guidance](https://water.ca.gov/-/media/DWR-Website/Web-Pages/Library/Files/Public-Forms/DWR1BST005v12Outlier-Detection-Best-Practicesfk.pdf).


The [USGS monitoring manual](https://pubs.usgs.gov/tm/2006/tm1D3/pdf/TM1D3.pdf) discusses fouling, drift, site variability and calibration. We used the greater of 5 µS/cm and 3% as a screening allowance for initializing the backup gauges. The 3% and 10% comparisons are scenarios. Neither is a confidence interval for a particular station, instrument or date. No calibration certificates, intake surveys or independent error distributions were available here.

Two different tests matter. First we changed the backup inputs and reran the predictions. Then we held predictions fixed and let each verifying reading vary. For a forecast x, baseline p and measurement y, changing y by e changes the squared error difference by −2e(x−p). The analysis computes exact worst cases under a fixed percentage shift and under an arbitrary perturbation within that band at each sample. A change of sign within the interval means the ranking is unresolved. A stable sign still does not rule out siting error or mistakes shared across sources. Small paired gains can be identifiable when both models are compared to the same noisy data. Absolute accuracy below the sensor error cannot be established from those readings alone.

## Where the water was measured

![Station positions across eight Delta channels](section-support.png)

The eight slices use the [DWR 10 m elevation model](https://data.cnra.ca.gov/dataset/f902e012-7d8d-429c-8a1a-2bf5b4312532/resource/d10040a8-4880-4f0e-90e7-86f57556bd9d) and local normals to the pinned directed channel lines. Each panel has its own horizontal span. Blank ground in the Highway 4 panel is missing terrain. Original coordinates are from regional overlays and the [state filing for Threemile](https://water.waterboards.ca.gov/waterrights/water_issues/programs/drought/tucp/docs/2022/20221101_cond9_usbr.pdf#page=126). Sensor depth, bank access and the precise position of the inlet can differ from the recorded pin.

The [Bureau of Reclamation station list](https://www.usbr.gov/mp/bdo/flow-wq-monitoring.html) places Middle River 91 m from our coordinate. The terrain changes from +3.57 to −3.95 m NAVD88. At Victoria Canal the alternative goes the other way, from −2.71 to +0.31 m. At Bacon Island the two pins are 292 m apart. At Rio Vista our water quality and USGS flow coordinates differ by 719 m. These can represent different sites or reference points. Neither catalog was selected according to model error. A separate lookup of USGS 00095 returned no simultaneous series at the three queried gauges. The fourth had no matching metadata. A second public feed would also need a check for duplicate hardware.


The projected location and one model cell on either side all preserve the signs of the gains at Bacon Island and Middle River on the three active starts of the original corridor test. This is only a longitudinal sensitivity test. At Emmaton the point is about 127 m to the left of the directed axis. A one-cell shift can change the local value by tens of µS/cm. In the six-lane test we compared the area-weighted bank column and the full section at the same longitudinal coordinate. Computing the difference inside a simultaneous rerun keeps unrelated changes to the numerical scheme out of the sensor estimate.

## Which hydraulic changes survived?

[USGS index-velocity and stage-area records](https://www.usgs.gov/data/index-velocity-and-stage-area-rating-tables-twenty-two-monitoring-stations-sacramento-san) explain why discharge uncertainty involves more than instrument resolution. The provisional 00060 benchmark uses like-direction sign changes bracketed by two readings on each side. Of matched reversals, 299 of 323 at Threemile were within one 15-minute reporting interval. Only 20 of 323 were that close at Rio Vista. Middle River had 51 of 300 and Old River 139 of 293. The interval is a timing sensitivity scale. Our interpolation does not make the underlying observations more precise.

Longer paths from the mapped bends gave a better local tidal amplitude at Threemile. Changing just that connection made a September Bacon Island error 40% worse. Changing just the Sacramento reach lowered median Rio Vista conductivity error by 14%, yet Cache Slough lost 13% in a November replay. Keep both path changes out. Review the actual cross sections, floodplain storage and water levels entering Cache Slough before changing lengths again.

Quadratic damping learned from two days of pre-issue velocities in New York transferred as a station diagnostic. It estimates attenuation from prior energy in each new location, then preserves every sign and the predicted net over the complete horizon. The four New York speed tests improved. Both independently evaluated five-day and full-horizon tests passed at Threemile and Bacon Island. Middle River had no excess to remove, and Rio Vista lacked a consistent gain. The postprocessor cannot supply junction fluxes. Its use of the full modeled horizon means that five-day results come from a separate calculation. It never uses future gauge values for fitting.


## What the outside trials contributed

In Rotterdam we tried a slope-limited vertical reconstruction, memory of the water swept by a moving layer boundary, and an extreme sharp interface. None protected both peak timing and magnitude at all the required depths. These alternatives change what the sensor would read, without adding salt. Revisit supply and storage before treating a missing peak as an instrument response.

At Morgan City a shorter consensus estimate did worse and a variable thermal decay increased category mistakes. Removing a daily cycle, a semidiurnal tide and a trend from the past 72 hours improved the pooled full-period temperature RMSE. We transferred the estimator alone. For the Delta it helped only when normal support was missing. It was not robust to drift.

## How much do the safeguards cost?

The nominal 25-hour and 72-hour alternatives gained 1.00% and 1.03% across the paired records. Applying a 3% low bias to both backup inputs pushed an individual Tracy error above the 5% veto for each method. Requiring three days of agreement also failed. The calibration allowance kept every supported station and interval within the veto under either 3% shift. At 10% low it still failed, by as much as 8.78% at Tracy. Do not use it as protection from major faults.

The screened gain for the retained update was 0.75%. Among 91 changed comparisons, 65 wins and 17 losses kept their sign even when each verifying sample could change independently by up to 3%. Nine remained unresolved. The bank comparison at Emmaton survived these scenarios too, but its gain was about 0.1% at that one meter. It remains a diagnostic, separate from the restart.

Before a live decision, repeat on unseen dates with timestamped issue-time inputs. Check the rating period for Threemile and compare section-integrated discharge to the raw acoustic velocity. Confirm the Middle River and Victoria Canal intakes and the operating depth at Emmaton with station records. Where those records cannot be obtained, retain the uncertainty in the comparison.

