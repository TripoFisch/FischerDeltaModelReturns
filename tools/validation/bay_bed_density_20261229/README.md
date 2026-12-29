# Where the current changes direction in Suisun Bay

Near Bay Point the lower and upper currents often move in opposite directions. Using the nearby salt gradient helped a little. The larger improvement came from asking **whether the flow itself was putting saltier water underneath fresher water**. In that situation we shortened the distance an eddy could travel vertically. When the currents acted to undo the layering, we restored the ordinary mixing calculation.

This reconstruction uses the observed mean velocity and observed conductivity. All three adequately sampled months for this last test come from **one** station. The windows had already appeared in earlier work. These results justify testing a mechanism with simulated salt. They do not validate an issued forecast, a change to the released model or a win against another model.

## What changed at Bay Point

The [last comparison](overturn.json) uses days 15–28 UTC of August 2021, January 2022 and August 2022 at CM24. All methods above the same observation mask have 3,614 complete quarter hours. A turn is a sign change for one depth half. Errors are mean absolute timing differences across the same 152 flood and 154 ebb turns. Velocity error is the mean of three monthly RMS errors.

| Pressure and mixing | Velocity RMS (cm/s) | Flood (min) | Ebb (min) | Correct opposing intervals / 144 | False |
|---|---:|---:|---:|---:|---:|
| Martinez–Mallard, 30 km | 5.867 | 10.43 | 7.11 | 12 | 0 |
| Adjacent, neutral | 5.730 | 10.08 | 6.41 | 12 | 0 |
| Limit length whenever stratified | 5.464 | 6.77 | 9.88 | 52 | 9 |
| Limit during stabilizing transport | **5.042** | **6.73** | 6.38 | **52** | 0 |
| Limit during opposite transport | 6.109 | 10.09 | 9.88 | 12 | 9 |
| Stabilizing, adverse calibration shifts | 5.221 | 7.61 | 6.39 | 46 | 0 |

The signed rule cuts about 12% from the neutral error and detects 40 more opposing intervals. It still misses 92. The 0.02-minute difference at ebb is a practical tie. One month's change was below a billionth of a minute. Individual velocities arrive at 15-minute intervals. Interpolation of a sign change gives fractions of a minute, with no claim of such instrumental precision. Opposing counts require both halves to reach 0.02 m/s in opposite directions on the same timestamp, with the right sign at depth.

| CM24 campaign | First half neutral → signed (cm/s) | Second half neutral → signed (cm/s) | Second half flood neutral → signed (min) |
|---|---:|---:|---:|
| August 2021 | 5.215 → 4.476 | 5.439 → 4.888 | 7.81 → 5.18 |
| January 2022 | 4.231 → 3.850 | 6.350 → 5.461 | 11.27 → 7.78 |
| August 2022 | 5.512 → 4.890 | 5.399 → 4.777 | 10.75 → 6.94 |

## How to transfer the hypothesis

In [overturn.py](overturn.py), positive speed points inland. Let U be the sampled mean, δ the lower velocity minus U, H the sampled thickness in metres and G the seaward minus inland lower conductivity divided by station separation in metres. This makes G positive for saltier water toward the sea. At CM24 and CM31 we used Bay Point minus Van Sickle over 5,876.82 m. At TOL we used Van Sickle minus Toland over 10,988.20 m. No absolute values are applied to G or δ. For an inland-positive distance coordinate, G is minus the longitudinal derivative. The exact directional switch is **δ from the preceding simulated step times G at this step greater than zero**. Zero selects ordinary mixing. Reversing both signs keeps the same switch.

1. Set D = 9.81 / 50² and β = 0.00075 / 1500 per µS/cm. The fractional density jump is β times the measured lower minus upper conductivity. Use N² = 9.81 max(0, jump) / (H / 2) as an approximation to the buoyancy frequency squared. Both layer centers are assumed half a sampled thickness apart. The actual sensors are fixed, so this assumption deserves a separate test.
2. With q = sqrt(D) |U|, advance the lagged friction speed w toward q using the fraction 1 − exp(−Δt max(w,q)/H). On a new record or after a gap set w = q and δ = 0. Ordinary mixing rate is 8w/(15H). Only for the stabilizing sign and N > 0, multiply by min(1, w/(0.1 H N)). The neutral length 0.1 H uses a mid-depth parabolic mixing length with von Kármán constant 0.4.
3. With the resulting rate r and step Δt = 900 s, solve (1/Δt + r) δ_new + D |U + δ_new| (U + δ_new)/H = δ_old/Δt + 9.81 H β G/4. Rebuild U + δ_new and U − δ_new. The two depths average to U exactly. No measured velocity difference controls the switch. The observed U still drives the calculation.
4. The corresponding longitudinal contribution to growth of the vertical conductivity difference is 2 δ G. Do not assume this term supplies the whole jump. At CM24 near slack the [straining check](strain.json) found mean absolute changes of 560 µS/cm over 15 minutes against 93 explained in scale by this term. Front translation, tributary and lateral supply, mixing and sensor placement are unresolved. A prognostic test needs conservative upper and lower transport and a separate vertical salt budget.

## What the controls ruled out

- [Bearing](bearing.json) recovers downstream directions of 278°, 234° and 224° at CM24, CM31 and TOL. This is the rotation used in the released acoustic profiles. The first principal current axis lies within 5.11°. A single straight line misses the change through the bend.
- [Measured conductance](gradient.json) confirms a consistently saltier seaward lower sensor after 25 hours of averaging. In January the lower minus upper mean was about 1,734 µS/cm at Bay Point and 18 at Toland. The latter is small compared with the offset sensitivity. In August 2021 Toland's mean even had the opposite sign. The independent series at CM31 has no height label. We excluded it from every stratification test.
- [Regional versus local forcing](compare.json) separates spreading the same contrast over 30 km from the real Martinez–Mallard record. Against that record the adjacent 25-hour slope wins five of five eligible second halves without a cosine correction and three of five with it. A planar fit to three stations reverses the inferred driving force in most of the partial winter CM31 and TOL records. It cannot support a general rule.
- [Path and energy tests](alternatives.json) include a circular bend, a short trailing average and clock shifts. The circular path implied a chord orientation wrong by 20° to 24°. The instantaneous adjacent slope improves velocity and both pooled tide timings over the regional control across five eligible second halves. A 15-minute delay loses one velocity win. Direct Richardson and energy limits improve flood timing at Bay Point while substantially worsening ebb timing. A binary switch on an observed increase in stratification did not resolve the problem.

See [checks.txt](checks.txt) for matched denominators, [the replay guide](reproduce.md) for the controls and [inputs.json](inputs.json) for attribution. Keep all published scores separate from operational forecast results.
