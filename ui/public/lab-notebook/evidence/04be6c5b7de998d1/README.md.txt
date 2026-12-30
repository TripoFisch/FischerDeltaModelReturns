# A dry cell should carry no dissolved mass

**Filling an empty cell with 1 m³ of water at unit concentration left only half a unit of tracer.** The former transport calculation added 1 m³ at the old concentration for stability. The extra water disappeared from the inventory when the step ended. The [new calculation](../../../python/fdmr_plugins/transport/__init__.py) uses the actual starting water, including zero. The earlier [hydraulic changes](../delta_flood_return_20261230/README.md) already apply in both versions of this comparison.

## Wetting and draining

The [registered test](protocol.md) covers starting volumes of 0, 0.001, 0.5, 1 and 10 m³. The entering water has concentration one and the other boundary supplies zero. At each starting volume we try three amounts of incoming water and three initial concentrations, check simultaneous inflow and outflow through one or two cells, then drain or leave the water at rest.

| Treatment | Mass errors above 0.00000001 in 85 tests | Largest absolute error, concentration × m³ |
| --- | ---: | ---: |
| Original 1 m³ cushion | 36 | 1.262 |
| Reduce the cushion to a billionth of a cubic metre | 7 | More than 10⁴⁴ |
| Count the actual inventory and solve short withdrawals together | 0 | Below 2 × 10⁻¹⁵ |

The smaller cushion left the same substep count. With almost no water at the start, a withdrawal can drain the cell many times in one interval. Charging the whole withdrawal at the old concentration becomes unstable. The [coupled bank calculation](../../../python/fdmr_plugins/transport/basin.py) solves the flooded cells and the nodes receiving their return together whenever the requested bank transfer could exceed a donor's water. What leaves then carries the same concentration the node receives. A cell with no supply keeps a label worth zero mass. An isolated, perfectly empty circulation can have no unique concentration and retains its massless labels. In a basin where every withdrawal fits, the ordinary explicit bank exchange remains.

The native two-channel river carries a synthetic tide of 24 cm amplitude over one hour. A six-cell basin connects to the middle node. We tested 60 and 300 s steps, two water solvers and four surfaces. The deep and shallow basins start with 2 m and 5 mm of water respectively. Dry ground starts 3 cm above the water. The fourth basin has a bank. One tracer is uniform. The other starts at one upstream, zero downstream and 0.3 on the floodplain. We used 64-bit and 32-bit water records and checked every step against initial mass plus imports less exports. The relative denominator is initial mass plus cumulative imports, bounded below by one.

* For the contrasting tracer with 64-bit water records, 10 of 16 runs originally exceeded the relative error limit of 10⁻⁸. None did after the correction. The largest error fell from 1.93 × 10⁻⁵ to 1.34 × 10⁻¹⁴.
* With 32-bit water records the largest relative error on those runs was 7.86 × 10⁻⁹ or less after the correction. Deep controls matched within roundoff. The uniform tracer stayed within 0.000001 of one in wet water.
* Separately, the browser's particle engine moved 2,000 particles from near the junction in each of 48 runs. At least one reached the floodplain in 30 runs. In 24 the count later fell. No banked case showed entry from this particular release. Total particle mass stayed at one within roundoff. A particle release at one time and place cannot verify a dissolved concentration, and these checks do not establish bank entry at every stage.

## Carrying each hydraulic interval into transport

The [second experiment](adaptive.md) checks a separate problem. In the ordinary stepped floodplain driver, the channel transfer used just the two outside flow values even when the solver had split the interval. The grid used all the intervening flows. The [driver](../../../python/fdmr_plugins/tidal_network/__init__.py) now hands over the same accepted flow history already used in the operated Delta driver. The endpoint comparison still uses the same water trajectory.

With the 5 mm basin and a 2 mm Newton increment limit, a 100 m³/s imposed river pulse generated accepted intervals from 18.75 to 150 s. One channel's largest step imbalance was 8,148 m³. The apparently uniform tracer ranged from 0.972 to 1.025. Recording those intervals reduced the water discrepancy below 0.000000001 m³ and preserved unit concentration to roundoff. The six converged divided runs had 44 subdivided records. With no subdivisions, the two accounting rules gave identical results using the same tracer equations. Across both repairs, the undivided control changed only at rounding precision. The 1 mm increment cap exhausted the solver's iteration budget in both the closed and shallow runs. Both failures are retained. A binding without interval support can still supply only endpoints.

These are synthetic conservation tests. They cannot measure a change in field forecast error, determine where New Hope flooded or resolve how fast a real marsh mixes. The implicit coupling may change the timing of a short return pulse. Some cases still require 400 transport substeps. A useful follow-up would check bank timing and cost against smaller steps.

## Reproduction

Run from the repository root with Python 3.11 or later. The first check needs only the recorded evidence. Full reproduction needs the matching native extension rebuilt from this source, NumPy, SciPy and local Git history containing 1194c3aae. That commit has the same two Python control files as the immediate pre-study revision. The historical functions load only in the comparison process. Both versions use the same corrected hydraulic solver.

```sh
D=tools/validation/delta_flood_tracer_20261230
python -I "$D/checks.py"
scratch=$(mktemp -d)
PYTHONPATH=python python "$D/reproduce.py" "$scratch"
python -I "$D/checks.py" "$scratch"
python -m pytest -q python/tests/test_transport_shoreline.py
```

See the [driver](study.py), [reproduction script](reproduce.py), [source receipts](sources.json) and [audits](checks.py). Separate files contain the original and corrected [cell tests](old-cells.json) and [new results](new-cells.json), [smaller cushion](smaller.json), [river controls](old-river.json) and [corrected river](new-river.json), [old records](old-steps.json) and [accepted intervals](new-steps.json), and [particle checks](parcels.json).
