# Upstream audit at Freeport

Use the private archive, original package, stable station projections and previously verified [two-section account](../fork_balance_20261231/reproduction.md). Keep the same validation Python path and Python environment. Retain the signed dead-end test in terminal_check.md. The data files and full trajectories stay private.

1. Run `freeport.py ARCHIVE_BASE PACKAGE PROJECTIONS BUDGET RAW`, with BUDGET pointing to the previous station budget files. RAW must be new. Check the archive and source hashes, channel station coordinates and quarter-hour rate identity before any measured comparison. The original terminal failure is deliberately retained.
2. Run `short_cut.py ARCHIVE_BASE RAW CUTS` as an independent control. Require each check inside the shorter control section, a separate absolute test at the closed tip and agreement with the original wider balance.
3. Run `grade_free.py PRIVATE LAB216 PROJECTIONS RAW CUTS OUTPUT`. Copy aggregate outputs here and use `verify_free.py` to check the reported averages, station comparisons, numerical identities and both water-control tests. No updates to an input, a public forecast or the numerical solution take place.

## Source and section

The archive applies RSAC155 as a positive source at node 330. The original schedule is in cubic feet per second. Multiply by 0.3048³ to get cubic metres per second. The rate is stamped every 15 minutes and the input file specifies the last setting. Compare the source with the instantaneous five-minute archive and separately with the time-weighted rate used by the water balance. Split solver steps and stored precision can cause deviations from a single 60% final, 40% preceding blend. Every closure check uses the actual transport rate.

From 330, channels 410–413 and the first half of 414 lead to the test meter. The midpoint is 22.609 km downstream of the input in model coordinates. The original calibration file uses 11,615 feet into 414 versus the historical benchmark's midpoint of 12,089 feet. Interpolating at the calibration point is a sensitivity. A difference between these model coordinates does not establish that the true flow meter moved. The station's hardware and the data used for boundary construction may overlap. This is not a fully independent forecast comparison.

The spur from 703 to 330 has no assigned inflow at its outer tip. The wide control includes all four additional channels. The short control starts at the source itself and explicitly counts the signed rate at the outlet of 700. See the separately registered terminal check for why a relative remainder at the tip is not the only diagnostic. Both tests preserve every modeled number.

## Understanding the evidence

The original source configuration requests Freeport discharge, a 25-hour average and a forecast from FPOC1. A missing upstream forecast can fall back to a held value. Neither the filename of a reconstructed input nor the presence of a forecast option proves which forecast was received at this issue. Evaluate the input itself and keep provenance uncertainty.

In starts.csv and pooled.csv the station member keeps the original estimate. Location moves only to the specified calibration point. Small unit and large unit test unit mistakes. Negative reverses the sign. Source is the upstream rate before the gauge. The three source alternatives hold the setting at issue, repeat the preceding 25 hours or use their mean. The estimate alternatives add the source change to modeled flow at the gauge with no propagation delay. That last approximation does not conserve the hydraulic network and cannot be promoted. It tests sensitivity to source error only. Source-window cases additionally smooth the archived forcing over the indicated number of quarter hours.

The time offset tests shift the compared value by the labeled number of five-minute steps. They use the same valid measurements and the common interior of the launch for every shift. The raw, mean25 and departure bands retain instantaneous discharge, complete trailing 25-hour means and the latest residual around those means. Each mean needs 100 valid observations in the same period. Weekly means restart in that week. Stations reported in levels.csv use only available water-level samples and subtract each period's mean error to avoid interpreting an unverified absolute datum.

The terms table breaks the signed station error into the upstream rate less measured flow, other sources, negative storage change and the residual of the numerical balance. All four terms sum exactly. Storage and lateral flow contributions can cancel the source error. This decomposition alone cannot separate an erroneous boundary from the tide present in the measured flow. A positive improvement count without consistency across both weeks and the other starts is insufficient.

## Numerical reproduction

The first short-cut implementation grouped the main and other external rates before adding the upstream face. That failed an exact dictionary comparison at node 330 for the 19 August DSM2 control. The original cumulative signed error was 0.33023799784359653 m³ and the regrouped value was 0.3302380016634743 m³. Both fractions passed. Before station scoring the exact check was restored by using the same addition order for its residual. The separate control-volume check still groups the external rates independently. The original relative threshold, absolute guard and original receipts are unchanged.
