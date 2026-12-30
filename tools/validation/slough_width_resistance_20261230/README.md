# Keeping mean drag fixed in the sloughs

The [full expansion test](../slough_planform_20261230/README.md)
added resistance to a reach which already had a friction coefficient.
This test assigns part of that budget to the changing channel shape instead.
The [score table](graded.txt) and [three starts and weekly checks](graded.json)
use the same observations and clocks. No operational settings change.

## Direction and memory

The two directional coefficients already include the conversion from flow
squared to head. Let their average be c and the existing quadratic coefficient
be b. At one nominal width the common part consumes 0.33% to 8.31% of the
original budget. All tested profiles leave positive residual drag. The
directional trial adds only the difference between each coefficient and c.
The mirror trial swaps directions. Changing the spacing tests map sensitivity.

A separate trial retains (b − c) times Q |Q| and applies c times S |S| to a
relaxing flow S. Start S at the initial discharge. Over each 300 s step take
an implicit update of τ dS/dt = Q − S with τ equal to nominal width divided
by mean absolute speed. The 173 to 1,718 second times are a hypothesis.
This idealization keeps the steady resistance equal to its original value.

The delayed term stores c τ |S|³ / 3 in head times volume units. Over each
step we calculate the work of the complete resistance, the change in stored
energy, the physical dissipation and the nonnegative extra dissipation due
to implicit integration. The four entries in energy_GJ appear in that order.
These are budgets for the resistance model. They do not measure energy over
the whole estuary. A signed correction by itself can give energy back.
The pressure solver uses the linear response around the original replay.
The profile terms are evaluated at the corrected discharge on each step.

## Result

Both treatments increased Sutter flow error in each of the six weeks.
In September the directional change raised its two weekly errors by
1.80% and 1.17%. Delayed drag improved the pooled relative level error
by less than 0.04 mm, with worse flow in all four supported Steamboat
weeks. All methods left 599 strong direction conflicts. Neither mechanism
warrants adoption.

## Verification

Set up the [original three clocks and two station groups](../slough_planform_20261230/README.md)
first. Use the following commands from that shell.

```sh
E=tools/validation/slough_width_resistance_20261230
export PYTHONPATH="$PWD/$E:$PYTHONPATH" OPENBLAS_NUM_THREADS=1 OMP_NUM_THREADS=1
mkdir -p "$L/resistance"
for day in 09-03 10-03 11-02; do
  python "$E/replay_resistance.py" "$day" "$L/broader" "$L/resistance"
done
python "$E/grade_resistance.py" "$L/resistance" "$L/meter" "$L/resistance/graded.json" > "$L/resistance/graded.txt"
cmp "$E/graded.json" "$L/resistance/graded.json"
cmp "$E/graded.txt" "$L/resistance/graded.txt"
python -m pytest -q "$E/test_resistance.py" "$G/test_banks.py" "$B/test_bank_terms.py" "$C/test_locations.py" "$Z/test_meters.py" "$J/test_forks.py" "$D/test_shear.py"
```

A new zero-loss control exposed an uninitialized comparison when no reach
qualified. The solver now returns the unchanged graph in this case.
The original 18 replay summaries reproduced byte for byte after that fix.
