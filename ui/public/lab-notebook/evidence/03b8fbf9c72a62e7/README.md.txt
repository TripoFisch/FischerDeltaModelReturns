# Can a small channel open into a moving Bay without an artificial jet?

The test joins six channel ends to a 2021 survey-based mesh with the 25 earlier contacts left in place. A tide moves the surrounding water. The imposed channel flows come from a previously examined Sturgeon run. They are model inputs, without any independent measurements of current at these six points. The experiments test conservation, continuity and cost. They do not measure forecast skill.

## What survived a stronger tide?

On 506 quarter hours of mixed tidal and pressure forcing, one numerical shortcut lowered the median time for the full crossing correction from **17.58 s to 13.30 s**, including 163 shallow steps returned to the direct solver. The preconditioned solver and direct solver agreed within 0.000000015 m/s on that grid. Both missed the strict diagnostic budget twice at the same older contact. Neither missed the looser release budget. The same archived endpoint velocities passed all 23,622 strict section-time checks when summed in double precision. The original failed test remains in [the batch comparison](engine.json). The [independent arithmetic check](arithmetic.json) separates integration precision from a shift in the velocity field.

The more ambitious reduced pressure space solved the mild one-day scenario but exceeded the residual limit by a factor of 7.18 in the stronger forcing. Correcting only the face speeds also left excess residual inside the Bay. Reusing a factorization as a preconditioner for a fresh solve preserved interior pressure balance on wet intervals.

| Fixed comparison | Original, mild | Original, mixed | Refined shoreline, mixed | Full mesh, mixed |
| --- | ---: | ---: | ---: | ---: |
| Times sampled | 97 | 506 | 127 | 32 |
| Wet accelerated steps | 97 | 343 | 83 | 21 |
| Native fallback | 0 | 163 | 44 | 11 |
| Maximum velocity difference, m/s | 7.46e−9 or less | 1.50e−8 or less | 7.46e−9 or less | 5.97e−8 or less |
| Direct calculation, s | 3.00 | 17.58 | 7.43 | 10.87 |
| Iterative calculation, s | 1.33 | 13.30 | 6.48 | 10.25 |

Only the original mixed scenario has three paired repetitions, with alternating run order. The other runtimes are single pairs on the same shared compute guest. The change involves one pressure-correction stage. It cannot support the same percentage claim for a complete forecast.

## Why the point of entry matters

At the original release locations the direct calculation returned an opposing velocity in 56 of 582 opening-times under mild forcing and 390 of 3,036 under mixed forcing on the original grid. Net flow through each face can be right even as the release moves the wrong way. Confined to the inlet triangle, a corrective profile removed most of these cases but created tangential jumps reaching 0.50 m/s on the refined grid. The [profile test](challenge.json) retains that failure.

Changing all triangles touching the affected nodes removed the velocity jump. One quadratic formula changed earlier midpoint readings. A quartic formula retained them but sharpened the gradient too much. Smoother polynomial edges and interior-only changes also failed. The [combined experiment](tangent.json) permitted small turns parallel to the opening and independent changes strictly inside each cell. The peak gradient stayed below twice the old patch maximum at every tested time and mesh. A single sign failure remained on the channel 464 axis, opening 27, forcing row 148.

## The final reversal

The channel 464 target was just −0.000615 m³/s. Normal speed on the face was 0.000000942 m/s. The 1 mm minimum setback put the point in an opposing current, only −0.000000540 m/s. Reducing the distance to 0.25 mm kept the sign on the full short line under a polynomial bound. That guarded method changed one of 4,572 opening-times and matched the sign on all of them. Merely removing the floor required a minimum distance of about 7 µm. Centering on each face passed the sign test but shifted the mapped axis by as much as 73.6 m. Distributing the opening over four depths and quadrature locations shifted some positions by 226 m. See the [launch comparison](launch.json).

A 0.25 mm numerical setback has no claim to geographic accuracy. No new trajectory or gauge observation validates the current within that distance. The launch check uses exact time slices and cannot determine where a particle moves afterward. A separate particle-travel test with the full moving velocity field, a surveyed channel cross-section and independent field readings would be needed before operational use.

## Record and replay

Each study has its own registered plan and immutable input manifest. The [replay guide](reproduce.md) lists the ordering and dependencies. Read [the input index](sources.json), [the checks](checks.txt) and [the compact endpoint index](evidence.json) for exact identities. The original [passage work](../bay_passage_20261229/README.md) names the survey and branch sources. All changes here are confined to experiment scripts. Sturgeon 2.1.3 remains unchanged.
