# Comparing a reach split at identical solver tolerances

Repeat the original [channel-cut protocol](channel-cut-plan.md)
and prepare the unmodified [hydraulic monitors](pressure-guide.md)
first. Use the same 2.1.3 solver and original operating commands.
In the experiment environment, run the following steps.

```sh
for p in 4 6 8
do
    for c in oct03 nov19
    do
        python -Bu cut_precision.py "$p" "$c" 0
        python -Bu cut_precision.py "$p" "$c" 1
    done
    python -Bu cut_precision.py "$p" collect
done
```

Power 8 requires an unequal pair at power 6. Each trial loads
the original forcing, includes the existing warmup, then records
the accepted substep count, operating-rule parameter and inflow
values and twelve water-level and discharge positions. The
`commands` count concerns any difference in those command vectors.
It does not mean every difference was a control action by a person
or at a particular gate. First differences include the warmup. The
peak errors in the decision table are after the issue time.

The local problem extracts all seven native 513 sections and six
midpoints, initial levels and flows and both equivalent end-level
traces. The control and extra junction are solved with identical
prescribed ends. In a separate positive control the initial inflow
at the first end is multiplied by 1.01 before advancing the divided
reach. Neither local run feeds anything back to the wider region.
A nonzero disturbance can be detected here even though identical
cuts agree to roundoff.

The stated tolerance is a Newton stopping criterion. Tightening
it alters which attempts subdivide. It is not an upper bound on
how two differently indexed networks will diverge after weeks
of nonlinear operations. An imposed time schedule of smaller
steps would be another numerical hypothesis, not one tested here.
