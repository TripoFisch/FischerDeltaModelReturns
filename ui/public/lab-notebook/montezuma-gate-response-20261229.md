# Separate five-minute gate commands from marsh hydraulics

[Sturgeon lab notebook](https://tripofisch.com/sturgeon/lab-notebook/montezuma-gate-response-20261229.html) · Suisun Marsh · 2026-12-29 · completed

The different gate response explains only part of the November Roaring River penalty. Reversing the exchange at National Steel changes the sign of its effect.

## Question

How much of the November conductivity loss follows a changed gate command?

## Method

Keep the same two hydraulic geometries. Replay only the two simulated radial fractions in both directions after exact repeat controls.

## Measured

Conductivity and discharge on the November 2 and August 19 replays, lead bands, radial commands and water and salt accounting.

## Results

Both instrumented replays reproduced the existing trajectories until the first intervention. All water, salt transfer, residual and local island checks passed. The two geometries generated 84 different post-issue radial commands in November and 349 in August. Warm-up had another 144 and 260 respectively.

At Roaring River on November 2, the two historical root mean square errors were 1,019 and 1,181 µS/cm. Holding the combined geometry to the baseline radial commands gave 1,147. Replaying the combined commands on the original gave 1,045. The former removed 22.5% of the excess squared error and the latter restored 15.0%. On days 3–5 the equivalent shares were 30.8% and 29.5%.

At National Steel in November the original and changed errors were 705 and 751 µS/cm. The controls gave 738 and 679. At the marsh outlet, simulated gross inflow changed from 32.72 to 30.51 million m³. The two controls gave 30.96 and 31.48 million m³. Outflow changed from 17.85 to 17.24 million m³.

August reversed the main comparison at Roaring River, from 1,139 to 911 µS/cm. The reciprocal controls gave 980 and 1,012. Across the regional bank in November the mean errors in the four arms were 398.86, 403.19, 402.05 and 398.53 µS/cm. August gave 347.16, 324.79, 329.14 and 337.53.

## Physics

The gate affects both salinity and discharge, but neither November test attributes half of the excess error to the differences in commands after issue. Changes in initial inventory or water routing remain plausible.

## Prediction

The command intervention knows a simulated future. It cannot justify an operating rule or an independent forecast win.

## Decision

Reject command timing after issue as the primary explanation. Keep the original configuration and address prelaunch conditions in a separate experiment.

## Limitations

Synthetic commands cannot establish the exact five-minute history in the field. These retrospective interventions are unavailable at launch.

## Reproduction

For nov02 and aug19 run gate_response.py CASE ARM with gcbase, gcpair, gchold and gcsend in order. Then run gate_response_review.py CASE. The later independent warm-up study uses distinct output names.

## Record history

- 2026-12-29 · Registered before inspecting the new numerical results.
- 2026-12-29 · Reciprocal controls failed the 50% test. Prelaunch flow is a separate study.

[Evidence and original files](https://tripofisch.com/sturgeon/lab-notebook/montezuma-gate-response-20261229.html#evidence) · [Record](https://tripofisch.com/sturgeon/lab-notebook/records/montezuma-gate-response-20261229.json)
