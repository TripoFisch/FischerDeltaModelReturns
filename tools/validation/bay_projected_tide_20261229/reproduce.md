# A balanced water flux and the time when layers move apart

These two studies use different information. The tank comparison is conditional on an observed horizontal mean throughout the event. The field forecasts see earlier profiles only. The measurements do not include matching operational predictions of both layers from a competing service.

## Recreate the work

First reproduce the [two-clock and UWA records](../bay_wake_transport_20261229/reproduce.md) in a sibling directory named wake-transport. Keep its original coupled.so, astronomy.py, scripts, numerical tables, receipts and the exact raw records. Use the same scientific Python, C++ and numerical library environment, including SciPy for the sparse linear solve. Use one BLAS thread. Copy the scripts and expected numerical checksum list in this folder into an empty directory named projected-tide alongside wake-transport. Keep immutable copies of the original receipts and frozen arrays' checksums for comparison. The first reading of the new survey list and the metadata stage require public HTTPS. All computations run offline.

```sh
export OPENBLAS_NUM_THREADS=1 OMP_NUM_THREADS=1
export PYTHONPATH="$RESEARCH/build/wake-transport:$RESEARCH/build/current-transfer:$ST/out:$RESEARCH/build/cadence:$RESEARCH/build/projections:$PYTHONPATH"
g++ -std=c++17 -O3 -Wall -Wextra -shared -fPIC -x c++ flux.cpp.txt -o flux.so
python -B flume.py check
for n in 4 8
do
  for r in 24 21
  do
    python -B flume.py "$r" "$n"
  done
done
python -B report.py
python -B slack.py
python -B survey.py
python -B new_data.py history
python -B new_test.py freeze
sha256sum -c sealed.sha256
python -B new_data.py targets
python -B new_test.py verify
python -B angle.py
sha256sum -c results.sha256
```

Only use the archived data with the corresponding hashes. Service responses can change. For a new retrieval, compare each URL and SHA-256 with [the receipts](receipts.json). The request clock will differ. A refreshed catalogue may require an older saved copy for exact reproduction. A change in compiler or numerical libraries can affect the final digits. The SHA-256 checks apply to the archived environment. Scripts use assertions, so leave Python checks enabled.

## Physical tank

Paul M. Branson (2025), [Laboratory 3D Velocity Fields of Shallow Island Wakes in Oscillatory Flow](https://doi.org/10.26182/wzfp-n564), University of Western Australia. The [repository](https://research-repository.uwa.edu.au/en/datasets/laboratory-3d-velocity-fields-of-shallow-island-wakes-in-oscillat/) lists CC BY-SA. The laboratory tables derived from those measurements are available under the same CC BY-SA terms. Changes include spatial and vertical averaging, velocity projection, simulation and statistical comparison. The raw recordings are excluded. Use the two earlier process variants and time masks, including the registered restart of Run21.

1. Retain every pair of adjacent complete columns outside the cylinder. Add open faces only on the camera perimeter. For incidence matrix D with outward orientation positive, initial face speed divided by grid spacing f and unit face weights, solve (D Dᵀ) p = D f. Replace f with f − Dᵀ p. This removes the horizontal divergence of the depth mean with the smallest sum of squared corrections. Check the residual and the orthogonality of the correction to the resulting flux.
2. The common variant uses that field at all levels. Full adds the simulated horizontal departure at each level from the 24-volume mean. Slab instead uses opposite velocities in two equal halves, their amplitude estimated at the sampled lower elevations. Consecutive layer divergences integrated from the bed give the vertical velocities. Each interior face transfers the same momentum out of the donor and into the receiver. External flow transports the closest simulated profile. Lateral and combined add horizontal molecular diffusion to full and slab respectively.
3. Implicit vertical diffusion and the pressure constraint still operate at every nominal substep. The pressure impulse fits only the mean at the observed elevations. The numerical substeps within transport enforce an outgoing fraction below or equal to 0.8. Face flows and pressure remapping serve different purposes. Internal water and momentum closure does not establish that the measured means satisfy the same unforced equations.
4. The balance table uses m/s for velocity and normalized momentum, and inverse seconds for volume residuals and top closure. Open volume records cumulative unsigned boundary crossings normalized by total volume. Open momentum sums norms of the net boundary impulses. Pressure and traction are accumulated norms. The refinement table compares the calculated lower streamwise departures at identical times. The check of a uniform field uses open through-flow without an island. The axis interchange includes a hole. Report uses the earlier fixed, bulk and return results on the identical sample masks. Timing penalties are seconds. The 5% comparison is primary, with 2%, 10% and higher image weights retained.

## Earlier instrument windows

Reproduce the [earlier seasonal profiles](../bay_tide_prediction_20261229/reproduce.md) and [NOAA survey profile checks](../bay_current_transfer_20261229/reproduce.md). Training spans the prior 28 days. For each of the two tide calculations the local speed and quadratic response terms are the same as in the earlier study. Fit both measured layers. Weight squared residuals by the reciprocal of the squared first-fit average velocity plus a squared speed scale. The scale is the RMS residual of the first fit to mean flow or, for the single-clock sensitivity, the RMS historical half-difference.

The shared blend uses the predicted two-clock mean u and its prior RMS residual s. The weighted estimates contribute s²/(s²+u²) and the unweighted estimates supply the rest. This gives slack-water timing more influence near a reversal and reduces its effect when currents are fast. Separate variants allow only the average or only the difference to change. The own variant uses the two clocks' individual weights before averaging.

Scores use m/s and minutes. Summary velocity errors weight issues equally. Wins and large losses compare each forecast to clocks, the unweighted pair. Counts concern opposing readings with at least 2 cm/s in both layers. A signed hit also requires the observed direction in the lower layer. False alarms score presence, so report any orientation losses separately. Sustained observations have a same-orientation neighbor at the exact scheduled sampling interval. An isolated observation can be real. Detection at 1 and 4 cm/s is a sensitivity test, not a calibration of the sensors. The two earlier observation sets have different sampling intervals. Timing uses unique turns and 90 minutes for a missed measured event.

## New survey transfer

Use [NOAA CO-OPS station metadata](https://api.tidesandcurrents.noaa.gov/mdapi/prod/) and [historical current measurements](https://api.tidesandcurrents.noaa.gov/api/prod/). These forecasts are independent research, not NOAA predictions. The [survey screen](screen.json) retains all considered deployments. Exclude the earlier SFB1201 and PUG1501 tests. Take up to four metadata requests in station order in each of SFB12, CLR22, PUG15 and LIS10, stopping at two eligible deployments per group. Require 43 days between deployment and retrieval, upward-looking instruments, 6 to 60 ordered, flagged bins, a six-minute interval, a flood bearing and 42 complete days beginning at the next UTC midnight after the first good reading. Keep no more than 60 bins to limit response size.

Use the [earlier profile extraction](../bay_current_transfer_20261229/issue.py) with an explicit new schedule. Train only on the first four weeks, with a minimum of 80% valid observations per fortnight. Fit at the recorded times and seal predictions for every possible minute of the following two weeks. Only then request the last two weeks. Verify hashes again when indexing by the actual reading time. Hold the last measured pair only if both layers were present at issue. Use all but the shallowest bin for the primary comparison and rerun with shifted bearing and narrower depth support separately. Do not pool those sensitivities. No failed deployment can be replaced by a new one.

## Follow-up after the sealed test

Angle reads the same archived time arrays. For the six additional stations it uses the sealed velocity series already checked against the archive. The additional methods are development trials. Plain, slack and middle substitute different vertical contrasts while retaining the shared forecast mean. Original changes the mean alone. Phase and size exchange the directions and magnitudes of the paired forecast vectors. Arc keeps the shared direction and interpolates the magnitudes with the original weights, recovered from the two endpoints of the linear blend. Compare the results to clocks and to joint. Energy error records the largest absolute discrepancy in squared speed over the issue. These calculations are independent of the hydraulic solver.
