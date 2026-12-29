# Which terms in the Sunrise bend balance are large enough to test?

Registered on 29 December 2026 UTC before the indicated numerical trials.
Use the six historical development starts from the Bay hybrid research
archive, Sturgeon v2.1.3 with its guarded salt restart and unchanged eight
excluded sites. The 2026 archives begin on August 19, September 3, October 3
and 18 and November 2 at 08 UTC for 336 hours and November 19 at 12 UTC for
332 hours. Preserve observed boundary reconstructions and all external inputs
except the stated gate changes. No independent holdout. Leave the protected
reserve sealed. No production changes. Compare against the previous margin
control at identical observed times. These replays cannot establish skill on
a live 14-day forecast.

This is a coefficient and length scale check only. Freeze before
looking at unpublished hydraulic depth or dispersion along this reach.
The placement of two tight turns in channel 479 is supported by the
[image route check](western-routes.md). Other implicated reaches do
not pass the same bank or bend screen. Use the exact same 479 base
centerline and orientation receipts. Compare model inputs between
the first five and last cases. DWR virtual sections do not establish
the current bed in the field.

For +0.5, +1 and +1.5 m in the original hydraulic coordinates, use
trapezoidal integration of top width to reconstruct area, interpolate
the wetted perimeter, and average sections using Simpson weights in
the same way as [the main branch study](pressure-coefficients.json).
Use +1 m as the central estimate. Flag inconsistency if median cross
section width is not reproduced or any formula fails for a level.
These estimates cannot be chosen using measured flow or salt.

* **Conventional bend resistance.** Use the mean of the four width-scale
  offsets in each reconstructed route. Define the extra head coefficient
  as the mean central path sum of squared sines of turns less the original
  mean. Require the difference positive also on the alternative paths.
  This subtraction tests the case where Manning resistance already pays
  for the older mapped bends. Compare the stronger assumption that no
  bend drag was paid, adding the full squared-sine sum on turns larger
  than half a radian in the central route. As previously, convert to
  friction by adding K R^(4/3)/(2gL) to the squared original Manning
  coefficient. This is a bound on an idealized loss, not measured drag.
* **Alternative lateral mixing scale.** Use the Fischer long-time
  longitudinal coefficient 0.011 U² W²/(d u*) with published definitions
  for mean speed U, width W, depth d and shear velocity u*. For the
  Manning slope, u*/|U| = n sqrt(g d)/R^(2/3), R=A/P, d=A/W, so the
  length multiplier of the magnitude of velocity is independent of U.
  Compare this to the original DWR dispersion length. Use SI units.
  Our shear velocity uses mean depth like the project's formula. Also
  report the ratio using hydraulic radius for the shear depth. No
  assumption of steady unidirectional flow is warranted in the slough.
* **High-risk finite development.** A transverse thread may never
  spread across the whole cross section between strong bends and
  junctions. Evaluate the minimum Taylor development distance
  x6=1.8 (W/2)² |U|/(R u*) from the existing Fischer convention.
  To test the opposite limit of long-time spreading, start with
  exponential covariance memory. For X=L and memory scale x6/6,
  integrate the instantaneous diffusivity fraction
  1−exp(−s/(x6/6)) over one transit from 0 to X and divide by X.
  The factor is 1−(1−exp(−r))/r for r=6L/x6. Multiply the long-time
  length by this factor. The factor must stay between zero and one.
  This tests one transit. It cannot reproduce all the memory effects of
  reversal or an incoming partially mixed plume.

A later trial can use these exact central coefficients only if
the station tables agree across packages, the original reaches have
interior transport faces and all formulae are physically admissible.
If all altered lengths differ by less than 1% from the reference
or no interior faces exist, defer scalar tests until mesh resolution
is addressed. The official model and all release settings stay fixed.
No new gauge scores in this check.

## Derivation and references

* [Fischer’s experimental analysis of bends](https://doi.org/10.1029/WR005i002p00496)
  connects secondary motion to both transverse and longitudinal
  mixing. It does not give a universal multiplier for this slough.
* [USACE longitudinal mixing](https://www.hec.usace.army.mil/confluence/wqetm/river-hydraulics/longitudinal-mixing)
  and [HEC-RAS water quality technical reference](https://www.hec.usace.army.mil/software/hec-ras/documentation/HEC-RAS%20Water%20Quality%20Technical%20Reference-v6.4.1.pdf)
  motivate the long-time comparison. See also
  `crates/fdmr-math/src/dispersion.rs` for the project's own
  Fischer and minimum downstream distance conventions.
* The finite development interpolation is an experimental modeling
  choice. It is not presented as an agency formula or a fitted result.
