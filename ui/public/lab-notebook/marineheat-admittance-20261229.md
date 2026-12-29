# Can the daily temperature swing indicate the effective mixed depth?

[Sturgeon lab notebook](https://tripofisch.com/sturgeon/lab-notebook/marineheat-admittance-20261229.html) · Water temperature on a marine edge · 2026-12-29 · completed

Daily temperature amplitude recovered the synthetic mixed depths but missed the summer response in the field.

## Question

Can a physically constrained estimate of heat storage respond to shallow and deep water without a hand-picked depth at each gauge?

## Method

Use each 14-day lookback to fit the two solar and two tidal frequencies in the prior study. Extract only the 24-hour component amplitude. Compute the first Fourier coefficient of top-of-atmosphere daylight at the latitude in the preceding 14 days, averaged across those days and multiplied by the original absorption factor 0.5. With the same 30 W/m² per K exchange to the air and three-day external renewal, solve the linear forced heat equation's amplitude balance for water column heat capacity. Limit effective mixing depth to 0.5–12 m. A vanishing daily amplitude chooses the large limit. Treat an impossible negative root as the lower limit. Apply this depth to the previous fading external reservoir model.

A separate phase check compares the fitted daily maximum to local solar noon plus the lag predicted by that same slab. Where the 24 h maximum differs by more than three hours, keep the original two-metre value as a distinct conservative alternative. Also compare a fixed survey depth on the full grid when the coordinate is physically wet or the original 2 m setting otherwise. For a second independent alternative use 0.4 and 0.6 absorption in the amplitude inversion alone, leaving the prior net solar input to the temperature calculation unchanged.

Run on known November and March cases first. Freeze the method before any July results and use only location, calendar, forecast weather and preceding instrument data for inference. No temperature error can feed the depth choice. Check the inversion against synthetic amplitudes with known depth and phase.

## Measured

Require lower pooled error than the original slow exchange at each of the four station groups defined by family and period. Retain all site and lead losses including the prior 0.1°C and thermal exposure checks. Treat sensitivity to the unknown heat fraction or phase as a failed depth inference.

## Results

All 21 synthetic inversions were within 10⁻¹² m of the prescribed depth. Expected delay and phase recovered to numerical precision.

Effective depth reduced November and March pier RMSE from 0.990 to 0.849°C. Requiring agreement with the solar clock gave 0.826°C. The July errors were 1.877°C for the previous two-metre model, 1.972°C with inferred depth and 1.862°C with the phase test.

At Alviso both seasonal comparisons worsened. Changing the assumed absorption from 40% to 60% shifted the July pier response from 2.242 to 1.759°C. The survey depth alone gave 0.955°C there.

## Physics

Daily tide, mixing and local heat transfer can change the observed swing independently of depth.

## Prediction

The inferred response fails the cross-season and slough tests.

## Decision

Reject automatic selection of mixed depth based solely on the daily temperature swing.

## Limitations

A daily water signal can include local releases, tidal currents or an aliased K1 component. Atmospheric humidity, wind, and optical attenuation remain unmeasured. Inverted depth is an effective response time.

A station hindcast cannot authorize an operational change. No deployment.

## Reproduction

Run quickcheck.py for the compact numerical audit, then use the linked replay guide for the complete computation. The input index distinguishes historical publications, station files and code identities.

## Record history

- 2026-12-29 · Registered hypotheses, calendar and acceptance rules before the calculation.
- 2026-12-29 · Reject automatic selection of mixed depth based solely on the daily temperature swing.

[Evidence and original files](https://tripofisch.com/sturgeon/lab-notebook/marineheat-admittance-20261229.html#evidence) · [Record](https://tripofisch.com/sturgeon/lab-notebook/records/marineheat-admittance-20261229.json)
