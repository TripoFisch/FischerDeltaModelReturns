# Reproducing the terminal contact checks

The [registered comparison](terminal-feedback-plan.md) changes one
term in an offline conductivity calculation. A [separate challenge](terminal-check-plan.md)
keeps the same rule and varies the computational clock and the length
of water in contact with the intake. The two studies test the effect
of the assumption, not the pump’s physical design.

## What must already be available

Run only on a private research tree with the same Sturgeon source
and frozen input receipts as the [original cases](gate-replay-plan.md).
The trial checks exact transport code fragments before instrumenting
the running process. Use the corresponding code version. Never point
the result folder at archived evidence. Each driver refuses a
completed case. Use a separate working copy and put only prerequisite
receipts there before starting.

- **Historical water**. Recreate the unaltered nbase history and
  300 s controller sequence on each of the six starts. Retain the
  original tracer inventory and all regional stations. Require the
  same flow and volume at channel 185. Do not use the alternate
  inlet, minimum-rule, storage, withdrawal or salt-allocation arms.
- **Time control**. Use [the nested runs](tp_resolution.py) tjbase
  and tj10 and [the schedule recorder](tp_matched.py) to obtain
  CASE-kmatch-steps.npz and its small JSON digest. Read the minimum
  substep count, not the forced fine-grid count. Each unrefined
  trial requires every original substep count to match the minimum.
  Each doubled trial independently verifies that count and uses
  twice as many equal tracer substeps. The water still advances
  at 300 s. A change to the global tracer clock can affect distant
  locations even though the local terminal rule does not.
- **Boundary and operations**. The imposed drainage records come
  from the historical packages. The [source cards](tp-source-cards.json)
  identify the exact forcing, dates and receipt chain. Retain the
  DeltaCD water and EC assignments at all ten returns. Preserve the
  original remote split wherever launch observations activate it.
- **Evaluation**. The five full periods use the ordinary station
  support. The later November 19 verification archive supplies
  measurements for a missing target. Never use this recovery to
  initialize or correct a run. Clock-matched DSM2 QUAL comparisons
  use the same 21 supported station periods elsewhere. There is no
  direct matched competitor at Tom Paine Slough.

The compact notebook records are not a substitute for the original
data packages, uncompressed histories, build environment or external
research archives. The supplied checksums permit identity checks
when those inputs are available.

## Trial order

Use one start at a time and keep each pulse's zero control before
its corresponding altered cases. The standard operating paths and
released libraries remain untouched.

```sh
python -Bu tp_feedback.py check
for c in aug19 oct03 nov02; do
    for a in mzero mterminal mstir msplit; do
        python -Bu tp_feedback.py "$c" "$a" || exit 1
    done
done
python -Bu tp_feedback.py score tp-fb-early aug19 oct03 nov02
for c in sep03 oct18 nov19; do
    for a in mzero mterminal mstir msplit; do
        python -Bu tp_disjoint.py "$c" "$a" || exit 1
    done
done
python -Bu tp_disjoint.py score tp-fb-complete aug19 oct03 nov02 sep03 oct18 nov19
for c in aug19 sep03 oct03 oct18 nov02 nov19; do
    for a in mzeroh msplith mshort mhalf; do
        python -Bu tp_terminal_challenge.py "$c" "$a" || exit 1
    done
done
python -Bu tp_terminal_challenge.py score tp-finer mzeroh msplith
python -Bu tp_terminal_challenge.py score tp-extent mshort mhalf
```

The first September attempt stopped on a preexisting river split.
The [disjointness check](tp-disjoint-check.md) records the interruption
and why the working transfer driver retains the unmodified split.
The divided branch is distinct from the terminal intervention.

## Physical interpretation

The pump platform is close to the end of a channel whose first cell
is 196.596 m long. For nominal contact the effective length is the
measured projection of the platform plus the approximately 39 m
to visibly open water in the [aerial survey](tp-map.md). Dividing
that length by the model cell gives a fractional exchange of about
0.299. The mobile reservoir remains the existing first cell. No
additional volume or new conductivity input is introduced. The
withdrawal takes the resulting mixed concentration. The adjacent cell
receives the compensating change to the incoming EC load, including
when the current points back toward the terminal.

The field survey does not measure that fraction or the location
of the actual return. The same geometry would yield a different
number on a different mesh. A useful local result cannot authorize
a universal fraction at other intakes. Independent measurements of
discharge, timing and intake water are needed. Compare reports at
identical physical positions. A single first-cell average, its
junction and a point interpolated at the pump represent different
observations.
