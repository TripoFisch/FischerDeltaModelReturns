# Transported mixing energy and confidence in opposing flows

This study uses two separate datasets. A laboratory calculation follows the two development runs around a model island. The instrument study reopens the 30 previously examined NOAA profiles. All results are diagnostics on previously seen records. The flume calculation requires measured water motion during the test. It has no forecast lead.

## Inputs and setup

Restore [the earlier paired currents and mixing study](../bay_turn_transfer_20261229/reproduce.md) and its dependencies. Verify their checksums. Run that study in a sibling directory called `turn-transfer`. Keep its fitted arrays, earlier NOAA survey folders, the bed and cadence scripts, and the UWA development records. Leave Run09 and the other reserved records closed. Copy this study's sources to a fresh folder named `energy-flux` under the same build directory. Use a single numerical thread, Python with assertions enabled, NumPy, Pandas, SciPy and the prior environment. Add `turn-transfer` before the earlier `tidal-vector`, `projected-tide`, `wake-transport`, `current-transfer`, `bed-observed/out`, `cadence` and `projections` paths on PYTHONPATH. RESEARCH names the directory containing build and src. All times are UTC.

## Laboratory flow

```sh
python -B column_cases.py build
python -B driver.py check
for s in 4 8
do
  for r in 24 21
  do
    python -B driver.py "$r" "$s"
  done
done
python -B column_cases.py collect
```

A C++17 compiler builds the local operator. The driver uses the earlier pressure projection and observation weights. Its point of comparison is flow in the lower half of the measured profile minus the average over all sampled elevations. The three repeated controls are common flow, full flow and full flow with stationary turbulent energy and molecular decay. The older curves from the original wake study remain in the score and timing tables.

Drift moves energy horizontally at the projected mean velocity. Volume accounts for the extra half layer at the first and last active shear interface without carrying energy away. Overturn uses those volumes, depth-dependent horizontal fluxes and vertical return fluxes. Slabs uses a two-part return. Bulk drift uses the common current for both fields. Work and bulk work also retain the kinetic energy lost to donor mixing as an extreme sensitivity test. They can include numerical diffusion. No case measures actual turbulent energy or solves an independently forced circulation.

The balance reports kinetic work and storage in m²/s² averaged over all water layers. Supply minus dissipation equals the change during the stress solve. Subtract net export and add donor work to get final retained energy. Negative is the lowest donor variance before clipping floating-point roundoff. Uniform measures the cell imbalance that a constant energy concentration would experience. Drift error is the flux balance at the edge of the camera field. A boundary inflow borrows the nearest available energy density. This check does not supply the unknown flow outside the recording.

An inherited reporting check assumed the stress contribution alone was the final energy. This failed when imported or donor energy also dissipated. We corrected the check to use the full retained store and kept the original identity for stationary controls. The numerical operator, budgets, thresholds and scores did not change.

The first transposition check exposed cancellation at nearly equal velocities. The discrepancy in bulk work was 4.37 × 10⁻¹² m/s. Rewriting the same donor variance around the old receiver velocity removed the cancellation. The original 10⁻¹² tolerance stayed in force. No measured cases were examined before the corrected check passed.

## Currents and uncertainty

```sh
python -B reliability.py
python -B residual.py
python -B heading.py
```

Use the site and launch inventory from the preceding study. The labels noaa, transfer, bay and external denote the earlier groups of 14, 6, 4 and 6 instruments. The first two groups include different waterways. The latter two separate San Francisco from Puget Sound, Delaware and Savannah. A group mean weights stations equally. Use the instrument identifier for the actual geographic comparison. An issue is a minute count since the Unix epoch. The data at a historical launch may have been revised since that date.

For the week estimates, fit 21 days and compute two simultaneous speed errors for every valid instant in the next seven days. Add each pair, keeping its sign and correlation, to the forecast from 28 days of history. See the [original velocity definitions](../bay_tidal_vector_20261229/reproduce.md). Joint fits the flow components independently. Spin adds a signed turning term. Interact uses the coupling between daily and twice-daily currents.

At each time the outcome can be opposition in one direction, opposition in the reverse direction or neither. Both depths must reach the indicated speed in m/s. Brier is the sum of the three squared probability errors, averaged over available times. Lower is better. A typical value of 0.04 is a score, not a four percent error. Coverage is the fraction of individual velocities in the nominal 90% ranges. Both counts pairs inside at the same time. Interval scores in m/s add range width to twenty times the distance of a miss beyond either end. A lower score rewards narrow, well-calibrated ranges. Probability bins have edges at 0, 1, 2.5, 5, 10, 20, 40, 60, 80, 95 and 100 percent. No time sample is treated as an independent survey.

In the event tables an equal-cost call chooses the most probable outcome, breaking ties in favour of no warning. The budget test ranks a fixed number of calls on complete six-minute schedules, before looking up observations. It prepares all six possible clock offsets separately. A shifted clock or a gap can change how many scored calls remain. False counts all calls without the right direction, including the wrong-sign subset. The previous study separated wrong signs in some tables. The heading check retains common target readings for each change in measurement support. Campaign omission summarizes sensitivity to an entire group of deployments sharing the first five station characters. It does not give independent uncertainty bounds.

The envelope calculation continues the extra turning force beyond the previous peak or damps it smoothly. A separate low-pass diagnostic replaces the slow part of a forecast with the joint model or seven-frequency tide. Its 25-hour average uses predicted velocities only, evaluated on a minute grid with 25 hours of padding on each side. Observed daily means appear solely in the error decomposition. The day 14 score needs 80% coverage. The uncertainty experiment and these velocity comparisons answer different questions.

## Wind and sea level

```sh
python -IB shore.py
python -B weather.py
sha256sum -c scores.sha256
```

The first command downloads [NOAA CO-OPS data](https://api.tidesandcurrents.noaa.gov/api/prod/). Restore the 18 original hourly responses under shore and the corresponding receipts for an exact replay. Compare digests before using a new download because public records can change. Never replace the original receipts with a new set without recording the change. The station IDs, hours, datum, units and URLs are in shore-receipts.json. [San Francisco](https://tidesandcurrents.noaa.gov/stationhome.html?id=9414290) covers the four June 2012 records. [Lewes](https://tidesandcurrents.noaa.gov/stationhome.html?id=8557380) covers the two Delaware records on different dates.

The weather calculation fits the last seven pre-launch days using at least eight valid six-minute samples per hour. The stress proxy is wind speed times the wind vector pointing downwind, averaged over the last six hourly readings. Setup means measured height less the astronomical prediction, each relative to the same datum. It includes non-weather effects. The six-hour change uses past readings only. The regression is centered on the prior week. Only rows marked prelaunch use no weather measurements after launch. Those calculations assume immediate access to the final archived values. The rows marked hindsight use actual later conditions solely to test a mechanism. They can never be used as a public forecast comparison. The trend error uses trailing 25-hour averages with at least 20 hours present, beginning after 25 hours. All velocity errors are in m/s.

The public evidence includes scored tables, code, input receipts and output hashes. The original camera arrays, current profile archives and temporary forecasts stay outside the repository. Reproducing the same floating point hashes requires matching dependencies and compiler settings.
