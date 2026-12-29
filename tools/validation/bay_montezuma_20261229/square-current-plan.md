# Can a circular-stem law survive strongly blocked square obstacles?

Registered 29 December 2026 UTC after the [external inventory](vegetation-controls-plan.md).
In the [Dutch comparison](vegetation-current-plan.md), separate
upper and lower currents beat a single speed, but some profiles
still missed by large amounts. Here the array is aligned, the
frontal area is large and the stems are square. Use no observations
to estimate drag or adjust the tested coefficients.

## Physical case

The [French source](https://doi.org/10.5281/zenodo.3871773)
and [Oukacine et al.](https://doi.org/10.1038/s41597-020-00791-w)
specify equal pitches of 0.143 m, square width of 0.064 m, height
0.0592 m above the grass and a 1 m wide flume. The grass is
0.005 m high. Treat its height as the roughness length proxy
rather than transferring the Dutch bed. Use all four flows,
identified by 42, 93, 98 and 148 percent of obstacle height.
Use independently metered discharge with a reported ±0.16 L/s
uncertainty as the response. Do not use velocities or discharges
as inputs. Use the measured mean depth and longitudinal surface
slope over x=4 to 14 m. Repeat using the bed slope 0.00105 and
published reference depth. These are conditional conveyances at
observed stage. Simulated slope and stage are not tested.

## Mechanisms and controls

1. Use the steady Sturgeon 2D face balance in shallow2d.rs.
   Choose a bed n equivalent to the prior stem balance with
   roughness ks, n² = ks^(1/3)/(64g), full cover and drag
   = 0.5 CD times frontal width per square metre. Also compare
   to plain Manning n of 0.012, 0.035 and 0.050.
2. Repeat the single-speed balance with drag limited to wetted
   stem height. Include the same Dutch logarithmic, layer-weighted
   logarithmic and Huthoff alternatives without fitting.
3. To test blockage, use both the published isolated turbulent
   [square value and channel correction](https://doi.org/10.1017/jfm.2014.455).
   CD0=1.9 and CD=CD0(1+CD0 b/(2w))² where b is the square
   width and w the pitch. There are many interacting bodies
   instead of one body in a narrow channel. This is an analogy,
   not a measured array coefficient. Also retain CD=1 as an
   unadjusted circular-stem control.
4. Independently compare using the fluid area instead of the
   whole plan area where water flows between the stems. Apply
   this correction to the single-speed and Huthoff forms with
   isolated drag, and to the native full-depth drag. Use pressure
   gradient reduced by the fluid fraction in the occupied layer,
   and convert an intrinsic layer speed to bulk discharge through
   the fluid area. Keep all effects separate from the channel
   correction in the primary comparison. As a strong alternative
   test the through-gap velocity in the drag force, equal to
   the lower-layer superficial speed divided by the clear fraction
   across one row. Do not apply the area correction a second time.

## Scoring

Check zero forcing, sign symmetry, continuity at submergence,
the common emergent limit and the particle-free native Manning
limit. Report signed and absolute error, root mean square error
in L/s, mean relative absolute error and counts within the
meter interval. Require relative errors under 15% in every run,
within the interval in three of four, lower root mean square
than the native isolated CD case and all three plain n choices,
and persistence under both choices of driving data. A successful
screen still cannot authorize a Bay vegetation coefficient.
Only one run overtops the array. Unmeasured wakes, grass drag,
near-bed resistance and nonuniform flow may matter.
