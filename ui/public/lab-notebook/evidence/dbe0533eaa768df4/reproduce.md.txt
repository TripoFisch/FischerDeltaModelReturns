# Return flow, tidal interaction and prediction uncertainty

## Evidence and preparation

This study combines two independent types of evidence. Laboratory velocities prescribe the depth-averaged forcing around a model island. They test a transport calculation. The instrument studies reconstruct a forecast of velocity from records ending before launch. All of the periods were available to earlier studies. We have no independent validation of these development choices or an equivalent DSM2 forecast of velocity at two depths.

Restore the [paired survey](../bay_paired_survey_20261229/reproduce.md) and its dependencies in the same layout. Use a new folder named modal-return below build and an assertion-enabled Python with single-threaded numerical libraries. Set RESEARCH to the parent of build and ST to build/bed-observed under RESEARCH. Use the same NumPy, Pandas, SciPy and compiler versions as in earlier work. Preserve the original profile metadata and acquisition receipts. Add paired-survey first on PYTHONPATH, followed by tidal-vector, projected-tide, wake-transport, current-transfer, bed-observed/out, cadence, projections and turn-transfer from the build directory. Python should look in the current directory before those folders.

## Laboratory

Use only Run24 and Run21 from the [UWA island wake study by Paul M. Branson](https://doi.org/10.26182/wzfp-n564). No observation from Run09 enters here. Retain the original wet-column masks, lower and mean sampling weights, clocks, regions and quality masks from wake-transport. The original mean and full donor score and turn tables are checked against the paired survey. Use the genuine first frame of each continuous sequence. Starting the fast run after the gaps matters.

```sh
python -B column_cases.py build
python -B driver.py check
for r in 21 24
do
  for s in 4 8
  do
    python -B driver.py "$r" "$s"
  done
done
python -B column_cases.py collect
python -B pressure_cases.py build
python -B prescribed.py
python -B sealed_rim.py
python -B projected.py check
for r in 21 24
do
  for s in 4 8
  do
    python -B projected.py "$r" "$s"
  done
done
python -B pressure_cases.py collect
```

The builds use C++17 and generate separate Python drivers from the earlier flume and reporting routines. Four independent laws can run at once. The 24-layer carrier is the field that moves water across a face. Momentum on the donor side comes from the full velocity field in every case. Common carries all layers at the projected mean. Full also carries them at the local deviation from that mean. One, two and four retain the indicated number of nonconstant cosine modes of the deviation. A trailing 2 on full, common or one in the tank tables denotes a second evaluation of advective fluxes. In the separate pressure tables the numerals instead refer to the number of modes.

The two-stage trial combines the initial state and the result of two donor updates with equal weights. The second stage uses new velocities and the new mean face flux. If the crossing bound fails, repeat from the original state with a smaller step. Rejected counts these retries. The weighted mean of the two kinetic energy losses is donor_loss. Combining velocities loses a further one eighth of the squared velocity difference between the initial and double-updated states. Both are integrated in m²/s² per layer and averaged over the grid. Positive energy_export leaves the viewed area. The budget covers transport only, before pressure and bed stresses. A two-stage transport calculation does not make the entire split solver second order.

The pressure trial changes face velocities for the modes that vary with depth. Let D give the signed differences of face rates into each cell, using outward positive at the first cell. For vertical mode k and m layers the vertical contribution to the dimensionless diagonal is

`lambda = (2 dx / dz sin(pi k / (2 m)))²`.

Solve `(D W⁻¹ Dᵀ + lambda I) phi = D u` for each mode with conjugate gradients. The horizontal correction is `W⁻¹ Dᵀ phi`. Each open face carries unit weight for edge trials or half weight for half trials. The vertical face rates follow by summing the corrected divergence upward from the bed. The vertical squared speed is proportional to lambda times the squared pressure variable. We test the pressure residual, kinetic energy norm and orthogonality per mode. With prescribed flow at the rim, the open boundary may do work. The original defect, term accounting for that work and energy gain are recorded in fixed.json. With zero anomaly on the rim, constant shear can change at the edge. That failed test is in flat.json. Neither failed variant ran on measured tanks.

The score is RMS error in lower minus mean streamwise velocity in m/s. Read the 8-step near and far results together with the high image-weight subsets, the 4-to-8 step changes in delta, and the penalized turning errors in seconds. Event cutoffs are fractions of imposed speed. A missed turn incurs one quarter period. These observations give no estimate of the unknown forcing outside the camera view.

## Gauge comparisons

Restore the USGS archive and earlier tide study as described in [the 14-day profile reconstruction](../bay_tide_prediction_20261229/reproduce.md). Read its original coverage.csv and use only the 27 previously opened starts. [USGS profile data](https://doi.org/10.5066/P14QSDXY) have 15-minute spacing. Reverse the sign of the seaward component and keep the other component as archived. Both must pass quality and wetness checks. The launch at 00 UTC on the fifteenth uses the previous 28 days to select contiguous reliable 0.3 m bins. No June or September 2022 reserved span or 2023 profile enters a fit or score. The NOAA surveys are the same 39 instruments used earlier, with six-minute sampling and true minute offsets. Revisions and publication delays are unknown. Some dates overlap. These are historical estimates and cannot be treated as issued forecasts.

```sh
python -B profiles.py
python -B current.py
python -B chance.py
python -B ranking.py
python -B attribution.py
python -B background.py
python -B comparison.py
python -B pulse.py
python -B confidence.py
sha256sum -c scores.sha256
```

All speeds and RMS errors are in m/s. Velocity metrics compare the two half-column averages. Vector error is the RMS length of the horizontal difference, calculated over both layers. The two-layer mean and half-difference have identical units. A good velocity prediction may still miss the moment the current changes direction. Unmatched turns cost 90 minutes. Keep a daily value only if 80% of scheduled readings are available. Holding uses the final scheduled profile when valid. Monthly and site comparisons weight the available launches equally. Timing averages weight the measured turns.

The joint reference fits axial and transverse components separately. Spin uses a signed rotary component of the tide. Interact adds the determinant of the once- and twice-daily tidal components to the rotation-invariant fit. The other component and acceleration variants use the earlier tidal-vector code. The measured table is an intentionally perfect-information test of how much sampled variation the cosine modes can describe. Energy is the sum of squared horizontal velocity anomalies over the selected bins. Its retained fraction is independent of velocity units. The cos alternatives filter prior profiles before fitting the turning model. The shape alternatives change predicted shear only. Both are scored on the original target profile. The even cosine modes have equal averages on the two halves and therefore contribute no half-column contrast.

A signed event requires simultaneous opposite layer velocities reaching the stated threshold at both depths. A direction error counts as false. In the chance table, a local rate is the historical fraction in each of the three classes, including neither. Paired errors come from predicting the final known week with the previous 21 days. The score sums squared errors over all three classes and averages them over the matched times. The 90% ranges are separate for each layer. A response later than the launch is never used to adjust the launch. The attribution table deliberately substitutes future measured components to diagnose the error, so those numbers have no forecast interpretation.

The hybrid trial changes either the depth mean or the shear and tests full two-component predictions. Unranked scores use actual recorded clocks. Only the equal-count test uses the first minute of every nominal slot for the forecast and requires a unique matched observation. The allowance comes from the joint forecast for the entire 14 days, including gaps in the eventual observations. Margin ranks by the smaller of the two signed speeds needed for opposition. Chance and excess use the probability and expected speed beyond threshold in the more likely or stronger direction. In the sustained test the actual observations must show at least two adjacent same-direction events. We retain all forecast calls and change only the outcome definition.

The background study uses the fitted interaction model to obtain prelaunch residuals. It takes complete 25-hour blocks ending at launch, requires 80% coverage in each and never bridges missing transitions. The scalar mean and shear persistence factors come from their lagged dot products. The coupled alternative maps the two components of mean and shear using one matrix with singular values bounded by one. The pulse study tests persistence after screening recent projection agreement and fits the mean error to local water height, change or both. It reads water level only for each USGS history. Last is the unmodified last-block residual correction. Hold in the other tables means repeating the actual velocity.

Tables ending in check retain full comparisons, individual sites and the result after omitting a site or campaign. In these tables removed identifies the single retained site when subset is only. The velocity intervals resample groups of simultaneous starts with replacement using a fixed seed and 10,000 draws. A single group gives no interval. Omissions and repeated observations help diagnose sensitivity and cannot substitute for fresh verification.
