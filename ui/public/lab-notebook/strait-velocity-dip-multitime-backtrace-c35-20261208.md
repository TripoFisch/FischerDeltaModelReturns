# Golden Gate subsurface velocity-dip + headland eddy profile and multi-snapshot arrival-sequence backward attribution (C35)

[Sturgeon lab notebook](https://tripofisch.com/sturgeon/lab-notebook/strait-velocity-dip-multitime-backtrace-c35-20261208.html) · Coastal plumes and bar waves · 2026-12-09 · completed

Tested a narrow-strait subsurface velocity-dip + headland-eddy profile on Golden Gate SFB1201 multi-bin ADCP (cutting local Golden Gate speed profile RMSE -52.86% from 0.1518 to 0.0715 m/s and residual RMSE -62.60% from 0.1184 to 0.0443 m/s) and 3-snapshot (+4h/+8h/+12h) backward source tracing (lifting posterior probability on true source from 0.435 to 0.546 and Top-1 accuracy to 50.0% across 36,000 trajectories). Cross-strait blind holdout in C36 immediately tested whether Golden Gate's velocity-dip transfers to other straits, proving it is a local Fort Point headland eddy rather than a universal strait constant!

## Question

Do local velocity-dip + headland-eddy physics fit Golden Gate SFB1201, and does multi-snapshot intersection improve #196 backward source attribution?

## Method

Evaluated Yang-Keulegan dip + headland eddy against SFB1201 bins 18/10/3 and ran 36,000 multi-snapshot (+4h,+8h,+12h) backward 3D trajectories.

## Measured

NOAA PORTS SFB1201 multi-depth ADCP bins (-2.5, -14, -26 m) and 12 blind 4-source x 3-buoyancy coastal spill scenarios.

## Results

Golden Gate SFB1201 local speed RMSE: 0.1518 (2D) / 0.1538 (open log) -> 0.0715 m/s (-52.86%); residual RMSE 0.1184 -> 0.0443 m/s (-62.60%).

Multi-snapshot (+4h/+8h/+12h) backward attribution: true-source posterior rose 0.4352 -> 0.5460 (50.0% Top-1 across 4 closely spaced sources).

## Physics

Headland separation eddies depress near-surface flank velocity locally at Golden Gate; multi-time observation intersection narrows M2 tidal-folding ambiguity.

## Prediction

Cuts local Golden Gate SFB1201 profile RMSE -52.9% (speed) and -62.6% (residual), and lifts backward true-source posterior mass 0.435 -> 0.546.

## Decision

Do NOT hardcode Golden Gate velocity-dip globally (falsified as universal constant in C36); restrict headland eddies to mapped headland curvature (#293).

## Limitations

Local Golden Gate dip constant over-fits Fort Point flank eddy and does not generalize to Puget Sound or NY Verrazzano Narrows (proven in C36).

## Reproduction

python3 tools/validation/strait_velocity_dip_multitime_backtrace_c35_20261208/run_c35.py

## Record history

- 2026-12-09 · Pre-registered strait-velocity-dip-multitime-backtrace-c35-20261208 prior to execution on runpod-bay.
- 2026-12-09 · Completed execution and blind verification for strait-velocity-dip-multitime-backtrace-c35-20261208.

[Evidence and original files](https://tripofisch.com/sturgeon/lab-notebook/strait-velocity-dip-multitime-backtrace-c35-20261208.html#evidence) · [Record](https://tripofisch.com/sturgeon/lab-notebook/records/strait-velocity-dip-multitime-backtrace-c35-20261208.json)
