# One tide through three entrances

In the historical replay, the principal lunar tide arrived about 11 minutes later at Marollegat than at Stavenisse. The serial model delayed it by more than two hours. Routing the tide over the actual submerged bed recovered the shorter delay before any change to the barrier opening. That separates the internal pathway problem from the entrance loss.

## A small test with its own failure criteria

Use only the 1,543 paired ten-minute clocks in the fully forced ordinary development period. Fit an intercept, trend, the 12.4206 h lunar component and, in the joint calculation, the 12 h solar and two diurnal components. Use both the isolated and joint estimates. The short period cannot resolve all nearby astronomical frequencies independently. No frequency, phase, area or friction parameter was chosen to match those observations.

Drive the [two-dimensional free surface](wave-design.md) at one frequency. Each interior face transports the same water out of one cell and into its neighbor. Waves turn through measured channels and over shoals. A relative response compares two modeled surfaces by their complex ratio. Multiply by the observed reference amplitude and divide the complex discrepancy by √2 to express the RMS contribution of this one constituent. This score excludes the daily residual, storm surge, higher harmonics and all other errors. The same formula applies to the fitted native response.

| Method | Roompot Binnen lag from outside | Stavenisse | Marollegat | Mean harmonic RMS |
|---|---:|---:|---:|---:|
| Observed | 43.7 min | 57.8 min | 68.4 min | — |
| Existing serial graph | 29.9 min | 84.9 min | 219.2 min | 55.33 cm |
| Existing graph and new physical dimensions, same multiplier | 20.9 min | 77.1 min | 213.4 min | 51.90 cm |
| 100 m survey and new dimensions, same multiplier | 62.1 min | 72.2 min | 83.9 min | 14.99 cm |
| 100 m survey and historical effective area | 47.7 min | 58.6 min | 71.0 min | 2.88 cm |

The last two rows use a reconstructed velocity vector when evaluating bottom resistance. The first pressure case delayed the three sites too much from the exterior while giving the correct interior sequence. If all three passages instead have exactly the same prescribed level, the mean error in the two inland responses relative to Binnen falls from 80.62 cm in the current model to 3.10 cm. That case cannot evaluate loss across the barrier.

## Check the meaning of opening area

The [earlier review](../bay_dutch_20261229/archives.md) traces the design estimates and physical-model coefficients. The [1991 Rijkswaterstaat evaluation, section 3.1](https://www.deltaexpertise.nl/images/6/66/Veilig-getij-deel-1.pdf#page=27) describes a completed effective opening of **17,550 m²**. Its definition already multiplies geometry by a discharge coefficient. Applying a further factor to an effective area counts a second resistance. This does not establish which water-level references or coefficient are appropriate to a specific modern model.

* The old native rectangle has 13,500 m² at zero, multiplied by 0.82.
* The revised dimensions allow 17,600 m² below mean level and a +1 m overhead limit. Applying the old factor gives 14,432 m² effective area at zero.
* The historical case uses 17,550 m² directly at zero. The time-dependent width term uses the 62 openings and the overhead limit in both revised cases. That convention is approximate away from the reference level.

Changing the definition has a small effect on the interior response. Relative to Binnen, the revised-dimensions vector solution scores 4.94 cm, and the historical effective-area solution scores 4.35 cm. Most of the remaining improvement relative to the sea is common to all three gauges. The latter solution moves about 891 million m³ per idealized half cycle. The [post-project historical average](https://www.deltaexpertise.nl/images/6/66/Veilig-getij-deel-1.pdf#page=31) is about 880 million m³. This comparison is approximate context only. Tide amplitude, survey year and averaging differ.

## Controls and limits

Two meshes aggregate the exact same areas, with 8,583 and 32,820 wet cells. Both retain one connected water body. The [100 m solutions](harmonic-100.json) and [200 m check](harmonic-200.json) include a constant drag speed, scalar iteration and vector approximation. The [comparison](harmonic-comparison.json) checks complex volume balance, dissipation and sensitivity to resolution. The first run **failed** conservation on every pressure case because the matrix truncated the gate conductance. The [correction](wave-correction.md) preserves that failure and repeats all cases with floating-point conductances. All six revised comparisons and three [historical effective-area cases](effective-harmonic.json) satisfy those numerical checks. On the latter opening, exterior-relative harmonic RMS is 6.49 cm for constant speed, 2.85 cm with scalar drag and 2.88 cm with reconstructed vectors. These tiny differences are no basis for choosing a preferred drag direction.

The 2D idealization excludes advection, Coriolis, gusts, bed evolution, wetting and the time sequence of barrier operation. The [time-domain challenge](littoral.md) is required to test actual water levels. Only a full dynamic case satisfying the [reserved-window rules](fresh.md) can support a transfer result.
