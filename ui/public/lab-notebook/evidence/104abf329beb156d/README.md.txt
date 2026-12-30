# Can the widths between junctions explain the slough tides?

The [position test](../sutter_meter_location_20261230/README.md) ruled out
a simple sampling explanation at Sutter. Here the gauge stays fixed.
We ask how much the actual banks narrow or widen the river between junctions.
The tests are retrospective. No rating, gauge or operating resistance changed.

## Map support

The [map screen](widths.txt) lists dimensionless head loss coefficients first
along the directed axis, then against it. The [profile file](widths.json)
includes every width and the rejected reaches. A missing chord stays missing.
Use the three-date mean modeled surface width as a ruler. Place normal lines
at half, one and two widths apart, keeping the pattern centered and omitting
the last nominal width near either junction. The tangent spans one width.
Use only connected water through the axis. Stop each side at four widths.
If a chord hits that limit, omit it. Exclude profiles missing more than 10%
of samples, with fewer than five useful points, with a median outside half
to twice nominal width, or with extremes beyond 0.4 to 2.5 times the median.

For the expansion test, depth stays constant. Normalize inverse widths to
unit mean. Sum the squared velocity drops only, ignoring gaps. Then run the
same calculation in reverse. This tests a sudden widening at every drop.
A gradual real channel may dissipate much less. Branches, seasonal plants,
changes in depth and shoreline vintage can also affect the apparent width.
The ranking and the difference between directions depend on map resolution.

## Coupled pressure test

The [scores](../slough_form_loss_20261230/graded.txt) show errors in m³/s
and metres. See [all starts and weeks](../slough_form_loss_20261230/graded.json)
for counts, losses and pressure checks. The unqualified station codes use
the original state discharge archive. The two sloughs also have a second
comparison requiring stage, velocity and discharge together. The branch
total requires all three discharges simultaneously. The two-station pools
weight each measured quarter equally. They are not additional gauges.

Across the 553 channels, change only the 17 passing the map screen at all
three spacings. The added head in the primary test is K Q |Q| / (2 g A²),
with K chosen by flow direction. Exchange forward and reverse for a negative
control. In a separate trial scale inertia by mean(width) times mean(1/width).
Another scales quadratic friction by the mean square of mean(width)/width
at fixed hydraulic radius. Both preserve mean cross-sectional area by
construction and leave storage unchanged. Neither includes the extra
expansion term.

Each five-minute step solves continuity and linearized momentum around the
original replay. Eliminate the pressure variables to find the response to
head losses on the active channels. Newton iteration evaluates the signed
quadratic term at the corrected flow. Restore the pressure field and verify
both equations. No water is added. A positive loss at a positive discharge
removes energy. A negative flow reverses the loss direction. The linear
response is a development test, not a rerun of full nonlinear transport.

The flow benefit at Sutter repeated in all six weeks. The Sacramento above
the Delta Cross Channel lost ground in all six, and Steamboat lost ground
in its four supported weeks. Reversing the directional coefficients helped
Sutter even more. This weakens the case for the specific expansion mechanism.

## Reproduction

Use the [meter setup](../sutter_meter_coverage_20261230/README.md) with
the pinned network, shoreline and station pages. Keep the projections
outside the source tree. In that same environment run the following.

```sh
C=tools/validation/sutter_meter_location_20261230
G=tools/validation/slough_planform_20261230
B=tools/validation/slough_form_loss_20261230
export PYTHONPATH="$PWD/$B:$PWD/$G:$PWD/$C:$PYTHONPATH"
mkdir -p "$L/banks" "$L/form"
python "$G/bank_widths.py" "$B47/input/extract.zip" "$X/turnerfork" "$L/banks/widths.json" > "$L/banks/widths.txt"
cmp "$L/banks/widths.json" "$G/widths.json"
export OPENBLAS_NUM_THREADS=1 OMP_NUM_THREADS=1
for day in 09-03 10-03 11-02; do
  python "$B/replay_banks.py" "$day" "$L/broader" "$L/form"
done
python "$B/grade_banks.py" "$L/form" "$L/meter" "$L/form/graded.json" > "$L/form/graded.txt"
cmp "$L/form/graded.json" "$B/graded.json"
cmp "$L/form/graded.txt" "$B/graded.txt"
python -m pytest -q "$G/test_banks.py" "$B/test_bank_terms.py" "$C/test_locations.py" "$Z/test_meters.py" "$J/test_forks.py" "$D/test_shear.py"
```

The two map extractions and two sets of 21 replay results agreed byte for
byte in their aggregate files. All 31 checks passed. Independent controls
include a scalar quadratic solution, reversing the flow and direction
together, a parallel waterway and known expansion and contraction shapes.
