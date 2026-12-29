# Can a spectrum of vertical mixing times improve a two-depth forecast?

[Sturgeon lab notebook](https://tripofisch.com/sturgeon/lab-notebook/sweep-trial-diffusion-20261229.html) · Bay-Delta water pathways · 2026-12-29 · completed

Eight diffusion modes were numerically enough for this simplified column. Adding them to the tide lost five Bay detections and six outside the Bay.

## Question

If stress near the bed changes quickly and water above responds slowly, can a diffusion calculation represent both?

## Method

Use a normalized column with no slip at the bed, zero stress at the surface and the first eight sine modes with odd half-wavelengths. Apply the earlier quadratic forcing smoothly over the column at every minute. The lowest mode relaxes in one radian of the M2 tide and the higher modes in that time divided by the odd mode number squared. Weight modes by their exact uniform forcing and half-depth contrast integrals, with the additional inverse eigenvalue in the steady response. Normalize to unit steady contrast. Subtract the instantaneous term and estimate the forecast shear correction using the same history as the single lag. Repeat with 16 modes to check truncation.

## Measured

Evaluate separately inside and outside San Francisco Bay. Compare equal-weight launch averages and individual losses. Require lower axial and vector RMS for the 14 days, days 1–5 and day 14 and no individual fortnight axial loss above 5%. Check omission of each survey campaign and retain hold only for valid final readings. Require flood and ebb timing with unmatched turns charged 90 minutes to be no worse and 2 cm/s signed hits at least as high with no additional false calls. Retain 1 and 4 cm/s. Preserve results even if the duration, event or instrument criteria fail. No production change. Compare against the interaction and report the single lag. Require lower shear RMS, preservation of the depth mean to 1e−12 m/s, signed steady gain of one, symmetry to 1e−10 m/s and less than 0.01 cm/s change in predicted shear RMS between truncations. This idealized column identifies no actual viscosity.

## Results

With eight modes Bay speed error fell from 5.8425 to 5.8402 cm/s and shear error from 1.8682 to 1.8625. Seven of eight sites improved. Signed hits changed from 199 to 194 and false calls from 113 to 110.

Outside the Bay the error fell from 14.0321 to 14.0286 cm/s. Four of six sites improved. There were 121 hits and 118 false calls versus 127 and 126. The full-vector delay gave lower axial error in both groups.

Doubling the modes changed the predicted shear by less than 7.4 × 10⁻¹⁰ m/s RMS on every issue. Steady response normalization, symmetry and preservation of the column mean passed.

## Physics

The idealized lower boundary and free surface allow a set of different mixing times. The calculation checks how much the sampled contrast could respond to such a spectrum.

## Prediction

The results were insensitive to the number of modes. The warning failure remains, and the test supplies no observation of the actual vertical mixing rate.

## Decision

Reject this diffusion response as a forecast addition. Retain the convergence test with the negative result.

## Limitations

Use the NOAA CO-OPS historical current survey catalogue already archived by projected-tide. Exclude all stations used in the 39-deployment comparison and every station with earlier profiles in current-transfer, projected-tide, turn-transfer and paired-survey. Select in ascending ID order. Check up to eight sufficiently long deployments each for SFB12, SFB13, PUG17, CLR22, CAB14 and NYH19, seeking four eligible per Bay campaign and two per other campaign. Apply the 43-day catalogue, 42-day data, six-minute cadence, upward-looking direction, flood-axis and 6–60 quality-bin tests in paired-survey. Use only the 28-day history before each launch and known tidal clocks. Require 80% of both the first 21 and the final seven training days for each view, and 80% of the verification period. Skip unsupported cases. Freeze predictions for all 20,160 future minutes and copy the seal digest off the compute host before requesting the two target weeks. Use the actual minute of each observation. Preserve gaps, exclusions and revised archival status. Survey dates can overlap earlier campaigns. These are new instrument locations within this comparison and retrospective launches. Operational receipt delays are unknown. No measured velocity result establishes flow across the entire channel, fishing success, a salinity forecast or a head-to-head with DSM2. Leave earlier USGS and laboratory reservations closed.

## Reproduction

Use the study guide and pinned inputs. Preserve the case clocks, station exclusions and earlier controls. Recreate intermediate arrays in separate private scratch.

## Record history

- 2026-12-29 · Registered the method and acceptance tests before looking at its results.
- 2026-12-29 · Recorded the results and the decision. No deployed settings changed.

[Evidence and original files](https://tripofisch.com/sturgeon/lab-notebook/sweep-trial-diffusion-20261229.html#evidence) · [Record](https://tripofisch.com/sturgeon/lab-notebook/records/sweep-trial-diffusion-20261229.json)
