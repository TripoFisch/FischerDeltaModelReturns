# Can the bank and the flowing channel remember different parts of the tide?

Earlier [South Delta trials](../bay_lake_motion_20261229/reproduce.md) let a margin fill as soon as the local water level rose and drain as soon as it fell. Here we test two kinds of delay separately and together. A restricted opening can make the side water slow to respond to a rise. A reversal can also cancel some of the salt spreading produced by different velocities across a channel. The actual water discharge and initial conductivity remain unchanged.

This is a sensitivity study on the six earlier development histories at 91c11d00f5442a68cefbb9db9ae2d5b19077a6e7. The earlier model water history remains the prescribed total volume at every site. There are no measurements of head differences across the bank or estimates of individual gate movements in this test. The pressure response below is a proxy. We cannot infer how changing the bank would affect the tide itself.

## Where the delay could occur

- [Field and operating evidence](../bay_grant_followup_20261229/operations.md) identifies side storage at Doughty Cut. The eastern barrier differs from the site of the western Grant Line flow gauge. Conductivity stations in reaches 205, 206 and 213 remain separate. The [channel sections](../bay_reaches_20261229/analogue-shape.csv) use the earlier [prelaunch area and width procedure](../bay_reaches_20261229/analogue.py). Nine sections represent channel 205 along 1,318.26 m. Width is an average across sections at the earlier modeled area. Hydraulic depth is area divided by width.
- [Discovery Bay imagery and paths](../bay_montezuma_20261229/discovery-route.md) give a 3,658.19 m route to the western sensor. Use the earlier rear fraction 1.255 × (1 − 0.3722) / 2.387 of the whole pool. Estimate depth by dividing the prelaunch mean storage by 2.387 km². Interior diameters along the path are proxies for alternative widths of the entrance. A single narrow location need not control the entire flow.
- [Sherman Lake imagery](../bay_sherman_followup_20261229/README.md) suggests a 1,560 m open ribbon within a 1,900 m surface width. The last storage test using that threshold worsened the regional average. This time all water remains active there. Use the apparent width contrast only to estimate a possible velocity variance.

## Pressure response

The [delay test](delay-plan.md) uses the Doughty water volume above the low point of the final 25 prelaunch hours, truncated at zero, as the equilibrium side volume. For the blind residential arm, equilibrium volume is a fixed fraction of the whole pool at each step. Actual side volume S approaches the changing equilibrium E according to

    dS/dt = (E − S) / T.

A surface of area A has a volume change A times its level change. With an idealized long-wave opening, a small level difference can drive discharge proportional to that difference times width b and wave speed c = √(9.81 × hydraulic depth). This motivates the response scale A/(b c). A first-order relaxation ignores reflected waves, friction thresholds and nonlinear head losses. It is a limiting model for the response to the main water. It does not compute the actual pressure at a gate.

| Arm | Timing at Doughty Cut | Timing in the western arm |
|---|---|---|
| 1 | T = reach length / c | T = route length / c |
| 2 | T = A/(b c) with total reach surface A and b equal to the mean width times the preceding tidal volume range divided by the peak volume | T = A/(b c) with rear surface A and b = 88 m |
| 3 | Two sequential response stages of T/2 with the same restricted opening as arm 2 | Two sequential stages of T/2 with b = 45.3 m |

The reach timescale represents a possible propagation delay using a first-order approximation. The two stages in arm 3 describe the pressure signal, with one actual water inventory. Each stage integrates a linear input over 300 seconds, using the sampled output from stage one as input to stage two. The response starts 25 hours before launch, initially at equilibrium. Its conductivity at launch matches the original local concentration. The [previous storage module](../bay_lake_motion_20261229/moving_side.py) moves the actual signed change each step. Doughty Cut mixes its bank water. The blind arm releases the newest water first. Check the total tracer including the bank and the mobile water, accounting for each transfer once.

In the records, opposite is the fraction of gross side movement during which actual and equilibrium volume changes have opposite signs. Tail is the fraction moving while equilibrium volume is steady. Neither quantity is the fraction of time during which the measured flow changed sign. The residence clock covers only water that entered and exited storage within the simulation.

## What a reversal can undo

The [canal](canal-plan.md) and [shoal](shoal-plan.md) experiments change a dispersivity, measured in meters. The model multiplies this length by local speed to obtain its dispersive coefficient. Estimate a reduction factor once at launch. Hold it fixed across the entire test.

Use the mean flow of the two faces divided by the modeled area at each of 300 five-minute intervals before and through launch. Call this signed velocity u. In the idealized two-speed cross section, fraction p has zero velocity and the rest travels at u/(1−p). Its velocity variance about the bulk mean is p u²/(1−p). Use the preceding volume range divided by peak volume as a proxy for p in each canal reach. At Sherman Lake use 1−1560/1900. The formulas do not prescribe either velocity to the transport model.

For exponential velocity memory with timescale T, a steady spreading coefficient is variance times T, the time integral of the velocity covariance. If this describes the configured dispersivity α, it implies

    T = α × mean(|u|) / (mean(u²) × p/(1−p)).

When velocity oscillates, the component still correlated with its exponentially weighted history is reduced by 1/(1 + (ωT)²) at angular frequency ω. This follows by integrating cos(ωt) against exp(−t/T)/T from zero to infinity. The mean velocity itself is unchanged. Apply the energy-weighted average of the factors to α.

- Arm 1 assigns all oscillatory energy to a 12.4206012 hour period and keeps the mean component.
- Arm 2 uses the squared magnitudes of the discrete Fourier transform over the preceding 25 hours, including the zero-frequency component. This assumes periodic repetition. Discontinuities at the ends can affect the high frequencies.
- Arm 3 uses the same spectrum and estimates T from a different mechanism. Divide a reserve p times mean volume by the gross rate of emptying over the prelaunch period. That rate is the sum of all falling volume increments in magnitude divided by the elapsed 25 hours. A temporary volume reduction may include throughflow, which limits this interpretation.

This approach preserves nonnegative spreading. It assumes that the effective dispersivity represents shear and can overstate the change if other processes dominate. No gauge errors set a parameter.

The [paired experiment](joint-plan.md) combines each delay with the canal response of the same arm number. It leaves Sherman Lake unchanged. Trapping and shear can represent some of the same physics. The paired trials assess the consequences of applying both. The interaction measure uses the combined change in mean modeled concentration minus the two individual changes at each eligible station and start. Root mean squared errors do not add in this way.

The [single-reach follow-up](isolate-plan.md) asks if the eastern control and western intake behave differently. It was registered after primary simulations began and before reviewing matched errors. Keep the turnover alternative fixed and change one transport length at a time. Check that it alone has changed before each transport calculation. Compare the three responses against the original canal arm 3 at the same stations. The [individual records](single-records.json), [scores](single-summary.json) and [checks](single-response.json) retain the combined comparison, all harm checks and paired reference sets.

The [additional spreading test](width-plan.md) followed the first canal results. It preserves the original spreading length. For a given section the linearized velocity contrast at fixed flow and depth has the magnitude of the relative width change. Approximate the missing velocity variance by the squared coefficient of variation of the compiled widths times mean squared velocity. Add variance × T × the spectral response fraction / mean absolute speed to the original length. Use three independent timescales, the time to travel one channel width, the time to travel a mean section interval, and 12.4206012 hours divided by 2π. These choices test alignment with lateral, longitudinal and tidal scales. This upper sensitivity assumes that the entire width contrast contributes additional variance. Consecutive sections along a channel need not represent distinct paths in parallel, and the original dispersivity may already cover this process. See the [individual records](extra-records.json), [matched scores](extra-summary.json) and [additional checks](extra-response.json).

## Interpreting the scores

Use the same August 19, September 3, October 3, October 18, November 2 and November 19 starts in 2026. The first five last 336 hours and the final one 332 hours. No new reserved observations were opened. Eight of 43 candidate gauges were excluded from the preceding initial analysis. Each gauge and start gets one vote with at least 24 matched readings. The regional mean averages these individual root mean squared errors in µS/cm. Overlapping windows and nearby stations share information. Small differences can fall well within sampling or instrument uncertainty. The forcing uses reconstructed histories, so this is no test of operational forecast skill.

The [station records](exchange-records.json) give the matched readings count, mean signed bias, change in mean modeled concentration, root mean squared errors, mass budget and physical settings for every run. The [score tables](exchange-summary.json) use the earlier [review procedure](../bay_drain_history_20261229/review.py). The hold reference is persistence except in the aligned comparison, where it denotes DSM2 QUAL. That comparison uses fewer stations and periods. A missing pair confers no win. Every increase above 5% stays visible across seven overlapping windows.

The [response tables](response.json) give the exact comparisons against the prior mixed-cut and newest-lagoon combination in the field named relative. They also report paired persistence comparisons, opening response times, dispersivity fractions, interactions and modeled pool changes. No in-arm sensor directly validates the concentration of a simulated compartment.

## Reproduction

Use a writable copy of these files and set VAL to the absolute tools/validation directory. Use Python 3.11 or higher with assertions enabled and NumPy for the standalone checks. The public command rebuilds the tables and verifies [digests](receipts.json) without the private water histories. The tests include a known linear ramp, constant states, causality, a two-frequency signal, a time shift and sign reversal.

~~~sh
export PYTHONPATH="$VAL/bay_lake_motion_20261229:$PYTHONPATH"
ruff check --no-cache --select F,E9 *.py
python -B bench_pressure.py
python -B proof.py --public
python -B verify_single.py --public
python -B verify_extra.py --public
~~~

To repeat the transport, follow the trusted native history and runtime setup of the [earlier source experiment](../bay_supply_origin_20261229/reproduce.md). Use a private scratch copy and point SCR to that folder. Keep the archives read-only and use one thread per worker. Each alternative starts from a fresh copy of the same state. The driver restores the original transport lengths before the next alternative.

~~~sh
export PYTHONPATH="$VAL/bay_lake_motion_20261229:$VAL/bay_island_return_20261229:$VAL/bay_drain_history_20261229:$VAL/bay_supply_origin_20261229:$PYTHONPATH"
for c in nov02 nov19 oct03 oct18 sep03 aug19
do
    python -B pressure_run.py "$c"
    python -B isolate.py "$c"
    python -B width_case.py "$c"
done
python -B proof.py --assemble
python -B proof.py --public
python -B verify_single.py --assemble
python -B verify_single.py --public
python -B verify_extra.py --assemble
python -B verify_extra.py --public
~~~
