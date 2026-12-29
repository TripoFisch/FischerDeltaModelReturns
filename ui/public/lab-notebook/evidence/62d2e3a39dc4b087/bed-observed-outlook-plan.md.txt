# Can tidal structure predict real upper and lower currents for fourteen days?

Do prelaunch vertical structure and separate layer harmonics help a fortnight-ahead current prediction without any observed future depth mean?

## Design

At each site predict the second fortnight from the first. Use signed along-channel currents at identical valid timestamps. Forecast both sampled half-depth velocities from the harmonic projection of their common mean with no shear, a fixed twenty-minute harmonic lead, a local residual shear law estimated in the first fortnight, and separate harmonic predictions for each half. Also include the last observed velocity per half and recurrence of the last two M2 cycles available at launch. Do not use any part of the second fortnight as a predictor.

Fit a fixed harmonic design with an intercept and M2, S2, K1, O1 and M4. Do not fit nodal corrections or a trend. The short training history cannot resolve every nearby astronomical frequency. Check that the independent half predictions reproduce the common harmonic mean. Fit the local linear residual, speed and acceleration only from the corresponding first fortnight. Evaluate the latter using the analytic derivative of the predicted column mean.

Set the USGS vertical selection using only pressure and wet-bin availability in the first fortnight. Use identical fixed bins in both periods. Require 80% coverage in both, keep unsupported rows, and do not treat observations at time of historical sampling as proof of operational availability. Use the first fortnight only to choose the training design and the common support indicators for scoring only.

## Evidence and decision

Report signed bias, RMS layer velocity error, opposed flows and direction-specific slack errors plus unmatched events. Compare the model variants on identical times, keep recurrence on matched support where available, and retain separate daily and fortnightly results. Require lower 14-day layer error than the common tide, smaller mean matched slack errors in both directions and no additional missed paired events on each separate May site before retaining an operational research candidate. This is a historical forecast reconstruction, not an issued product.

## Calendar and protection

Public NOAA history for Roe Island Channel, Middle Point and Carquinez Strait from 1–28 August 2013, Hudson River Entrance from 1–28 September 2019. Public USGS CM24, CM31 and TOL instruments from 1–28 August 2021, January 2022 and August 2022. All are earlier development records. Reserve 1–28 May 2022 at CM24 and CM31 as separate temporal checks on previously unseen velocity records from the same archive, with no TOL observations expected. For each 28-day period estimate all site parameters using only the first fourteen UTC days. Freeze methods before opening any May data. Score days fifteen through twenty-eight without retuning and show unsupported blocks. Preserve every salt, gate and 2025 holdout. Use revision ff65dbf725efdc0de619ea33758be256a3dae82b. Run on one CPU with 2 GiB in private scratch. Do not publish raw data.

## Limits

The NOAA flood heading is deployment metadata prepared with hindsight. No contemporaneous forecast or competitor run is available here. A single current profile samples only part of the channel.
