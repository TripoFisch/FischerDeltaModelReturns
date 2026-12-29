# Tidal velocity at additional coastal stations

## What was known before scoring

These are historical reconstructions from NOAA CO-OPS current profiles. A deployment can supply many thousands of readings in the same tide sequence. Several instruments can belong to the same survey. Measurements and quality flags come from an archive revised after the launch dates. We do not know when each observation originally became available. Do not interpret these tests as issued forecasts or pair them with a channel discharge prediction.

Start with the [preceding instrument study](../bay_modal_return_20261229/reproduce.md), including its [survey inputs](../bay_paired_survey_20261229/reproduce.md). Keep each earlier study in a separate folder as instructed. The example below assumes a fresh build/sweep-trial working directory with this study's Python files and C++ text, a working C++17 compiler, Python 3.11 or later, NumPy, SciPy and Pandas. Use single numerical threads and keep assertions enabled. Keep the reference CSV, JSON and checksum files outside this new working copy. Set RESEARCH to the parent of build and ST to build/bed-observed under it.

```sh
B="$RESEARCH/build"
export OPENBLAS_NUM_THREADS=1 OMP_NUM_THREADS=1 MKL_NUM_THREADS=1
export PYTHONPATH="$B/modal-return:$B/tidal-vector:$B/projected-tide:$B/wake-transport:$B/current-transfer:$ST/out:$B/cadence:$B/projections:$B/hybrid:$PYTHONPATH:$B/turn-transfer:$B/paired-survey"
python -B retrieve.py inventory
python -B retrieve.py history
python -B seal.py
sha256sum -c sealed.sha256
sha256sum sealed.sha256
```

Use the [NOAA CO-OPS API](https://api.tidesandcurrents.noaa.gov/) and exact query addresses in receipts.json. For a replay use the archived response bytes with their receipts, first for metadata and history, then for verification. Filenames ending in -0 through -3 are the preceding 28 days, -4 and -5 the next 14. The last two weeks must stay outside the study folder until predictions are sealed. Preserve the 2012 and 2013 Bay campaigns and the attempted non-Bay surveys in screen.json. Do not substitute sites when a history fails.

The original digest of sealed.sha256 was `def66234b34b5a32c9d60d76d256c9526e0e6e7911ceb4010ec35b1e75b4dc5f`. A second computer verified the file at 20:34:58 UTC on December 29, 2026. The first verification-week response was recorded at 20:35:10 UTC. The seal also covers scripts, pre-issue receipt digests, the schedule, the selected layer geometry, the numerical forecast arrays by digest and the call schedules. This supports the order of the run. It is no guarantee that public historical information was unknown elsewhere. Numerical libraries and later agency revisions can change reconstructed hashes.

```sh
python -B retrieve.py targets
python -B judge.py
python -B trial.py
```

Check each raw file against its receipt. For example, compare the SHA-256 digest of raw/SFB1301-4.json with the value at SFB1301-4.json in receipts.json. The next stage of the download rechecks the seal. The judge verifies the original inputs and loads the numerical arrays only when their values match the frozen digests.

## Reading the results

The primary velocity comparison uses the actual minute of each profile. RMS errors in the CSV files are in m/s. Each forecast gives two horizontal velocity vectors, one for each half of the usable measured column. The axial component is positive along the archived flood direction. Shear here means half the difference between the two axial velocities. Vector RMS uses the length of the horizontal error at each depth. The forecast comparison gives each usable launch equal weight. Turn timing in minutes weights observed turns and charges a missed turn 90 minutes. At least 80% coverage is required for each scored day or window. A lower probability score is better. Each row of the probability table includes all three outcomes, with each possible direction of opposition and neither. Nominal 90% intervals apply to individual layer velocities.

- coverage.csv gives locations, dates, usable samples and eligibility. response.json records synthetic checks and changes from the control. The control is the interaction between fitted once- and twice-daily tides. The older joint fit uses separate axes. Holding uses the last scheduled reading where valid.
- trial.csv, day.csv and sign.csv give the exact-time results. In test.csv, control identifies the comparison. A negative error difference means smaller error. In rows marked only, removed is the one station retained. A base view uses the original forecast on the same readings as an alternate heading or a narrower depth range.
- For the fixed counts, score the first minute of each six-minute slot selected before observations. Compare with the unique recorded profile in that slot. No forecast receives a replacement for a missing reading. Opposing layers must both reach the cutoff in opposite directions. A wrong direction counts as false. For the adjacent test the observed sign must also occur in a neighboring profile exactly one scheduled interval away. This counts readings, not independent reversal episodes.
- The measured-current profiles verify a local response. Preserving their two-layer average cannot demonstrate conservation in a full channel network. An angle change of ten degrees tests the sensitivity of a result. It is not an estimate of sensor calibration.

## Delayed shear and the follow-up

The prelaunch interaction fit supplies the mean current at one-minute intervals beginning 48 hours before the history starts. There are no additional observed velocities in those 48 hours. An exponential response to the current minute has weight `1 - exp(-1/tau)` for tau in minutes. Subtract the instantaneous speed times velocity from the delayed drag. Apply a two-by-two least squares map of that difference to the observed prelaunch shear residuals, without changing the mean velocity. The first delay is one sixteenth of 12.4206 hours. Variants delay speed, velocity or the full product.

The idealized diffusion response uses vertical frequencies `k = (2j+1) pi / 2` on a unit column. The product of uniform forcing, the layer integral difference and steady inverse eigenvalue is proportional to `(1 - 2 cos(k/2) + cos(k))/k^4`. Normalize the signed weights by their sum. Each mode relaxes in `12.4206 / (2 pi (2j+1)^2)` hours. Compare eight and sixteen modes without fitting a diffusivity to the verification readings.

The following separate experiments were designed **after** seeing those forecasts. Preserve the original 66 launches and these 14 as distinct groups. The speed and direction controls must reproduce the sealed estimates. Verify that no previous held-out dates have entered the calculation.

```sh
g++ -std=c++17 -O2 -ffp-contract=off -fPIC -shared -Wall -Wextra -Werror -x c++ lag.cpp.txt -o lag41.so
python -B distance.py
python -B episodes.py
python -B anchor.py
sha256sum -c scores.sha256
```

The travel trial multiplies the relaxation rate by current speed divided by prelaunch mean speed. The energy trial first smooths squared speed. In the cubic trial, speed g obeys `d(g²)/dt = 2 (s³ - g³) / (3 tau U)` where s is fitted speed and U is the mean fitted speed over usable history times. The timestep is one minute. The speed update uses the nonnegative root of the implicit equation. All four extensions retain the same mean current. The adjacent forecast rankings use the stronger same-direction neighbor to limit or average the current margin. Compare the scheduled counts, retained observations and exact time gaps in the carry tables. No new observations enter these follow-ups.

## Distinct periods of opposition

The last comparison came after inspecting the profiles above. The earlier ranking code excludes one USGS launch with insufficient prior observations. Predictions are ranked over the entire scheduled grid, before consulting any gaps. The triangle uses linearly decreasing weights that reach zero 30 minutes away. The other rule takes the strongest neighboring paired margin within 30 minutes, reduced by a full threshold per 30 minutes of separation. clock-calls.csv and clock-group.csv report the scheduled and supported counts. The complete-count analysis drops whole launches if a scheduled call of any evaluated method is unobserved. It is a sensitivity check after issue.

The episode test uses the exact times of all valid profiles. Only adjacent opposing samples of the same sign and exactly one scheduled interval apart form an episode. The joint prediction sets the count and the comparison time for each of its own episodes. The other forecasts place their calls at the strongest remaining times, excluding another same-sign call within 30 minutes. The matching routine pairs times in order, maximizing matches first and minimizing the sum of absolute offsets second. A call without a measured counterpart may be wrong or unverified because the observations have gaps. The penalty column is minutes per measured episode, with 60 minutes assigned to a miss. No physical event duration or forecast reliability outside these records can be inferred from these counts alone.

The final timing check retains the sign and count of the original predicted episodes. Its three alternatives move each midpoint toward the strongest same-sign margin, toward the smallest absolute current averaged over the two layers, or halfway to the strongest margin. Only the prescribed forecasts are searched. The candidate times are bounded by the neighboring midpoint bisectors and a 30-minute radius. An equal forecast score favors the smallest time shift and then the earlier minute. The unshifted reference is checked exactly against clock-episodes.csv. The matched time errors can use different observed episodes as the timing moves. Read them alongside the penalty and match counts.
