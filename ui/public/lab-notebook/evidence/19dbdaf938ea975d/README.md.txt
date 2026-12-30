# A pool can finish filling before its next hydraulic step

The [continuous settling analysis](../hope216_settling_20261230/README.md) found a problem with some nearly stationary calculations. This transfer test uses three other pool geometries and analytical solutions. It asks whether a model can finish the last small exchange exactly while preserving the usual discrete calculation before the arrival time.

## Controls from the existing hydraulics tests

All three reservoirs have a uniform surface area of 1 km².

| Reference | Opening | Exterior level |
| --- | --- | ---: |
| [Rust drainage test](../../../crates/fdmr-math/src/saint_venant/tests.rs) | Symmetric orifice with 50 m² effective area | 0 m |
| [Rust gated pool](../../../crates/fdmr-math/src/saint_venant/tests.rs) | Two 5 m weirs with a −2 m crest, coefficients 0.8 outward and 0.6 inward | 0 m |
| [Python breach case](../../../python/tests/test_breach.py) | One 50 m opening with a −1 m crest, coefficient 0.4 | 0.5 m |

The test reuses these shapes with a prescribed constant boundary. The last case holds the mean of its original tidal forcing fixed. It does not evaluate the original transient tide, a breach opening or an observed field event. The [matrix](matrix.py) checks the 14 weir directions and levels against the native flow function. Every input uses the instantaneous flow law with consistent starting flow.

Each moving control starts above or below the boundary by 10⁻¹², 10⁻⁵ or 0.02 metres. Test intervals include fractions and multiples of the analytical settling time and fixed durations of 75, 150 and 300 seconds. Nine rest cases start exactly at equilibrium. The fixed intervals check whether the result depends on constructing the duration from the expected answer.

## Two independent routes

The [candidate](local_event.py) uses the prior piecewise storage-time integral for weirs and the constant integrand for a fixed orifice. If equilibrium falls inside a step, it records the signed volume required to equalize, sets the endpoint flow to zero and allows no further transfer. A repeated stationary interval must move zero additional water. Before arrival it keeps the previous θ = 0.6 scalar discretization. Only rounding within 16 floating-point spacings is allowed when deciding exact time ties.

The reference follows the full continuous trajectory. With x = √|head| and constant surface area A, x decreases linearly for an orifice or when the fixed exterior is above the pool. For a pool draining over a submerged weir with exterior depth D and positive coefficient k, the angle arctan(x / √D) decreases linearly at rate k √D / (2 A). The reference inverts the appropriate expression and stops at zero. The numerical and analytical settling times differed by less than 10⁻¹² seconds.

## A successful endpoint can still create a bad transition

| Geometry | Moving arrivals | Detected by sign reversal alone | Preserved earlier steps | Already at rest |
| --- | ---: | ---: | ---: | ---: |
| Orifice | 42 | 24 | 24 | 3 |
| Directional weirs | 40 | 22 | 26 | 3 |
| Breach | 42 | 24 | 24 | 3 |

The event calculated the right transfer at all 124 moving arrivals, including 34 on the fixed-duration grid. It preserved 74 earlier steps exactly and the nine resting cases moved no water. The largest numerical water imbalance was below 4 × 10⁻¹² m³. A reversal-only trigger missed 54 arrivals. Simply clipping the endpoint while retaining the old weighted flow failed the volume check in 64 of the 70 reversing cases.

But keeping the usual discrete step up to the instant of arrival caused a jump. In the orifice case starting 2 cm below exterior level, changing the duration from 99.9% to 100% of the settling time changed the true transfer by **0.02 m³**. The candidate changed it by **443.93 m³**. The preserved earlier step retained its original error, then the event correction removed it all at once. Across earlier steps the largest retained error was 632 m³.

Do not use this switch as a model update. A continuous calculation through the approach to equilibrium deserves a separate test. Zero end flow and nonzero volume over the interval still need separate handling.

## Preconditions and limits

Nineteen negative tests require an explicit refusal. A dynamic channel connection, an unconfirmed stage history, varying or unequal levels, an operational change, a source or sink, a velocity head, an invalid device, a change of flow regime or an inconsistent incoming flux prevents this calculation. A constant observed sample pair alone is insufficient. These tests concern one independent uniform reservoir with one device type, with no representation of exchange among different nodes. They do not diagnose transport or imply that the earlier recorded solver states would pass the incoming-flux guard.

## Reproduction

Use the project Python environment and the two prior study folders. From the project root run

```bash
D=tools/validation/hope216_pooltransfer_20261230
EQ=tools/validation/hope216_equilibrium_20261230
REL=tools/validation/hope216_settling_20261230
PYTHONPATH="$PWD/$REL:$PWD/$EQ:$PYTHONPATH" python -B "$D/verify216.py"
```

[The plan](plan.json) records inputs and selection. [The matrix](matrix.json) preserves successful, adverse and unsupported cases. [Verification](verify216.py) reproduces the outputs and checks the [transition comparisons and numerical bounds](checks.json).
