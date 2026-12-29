# Replicate the five-location Bradmoor experiment

Use the original [hydraulic controls](pressure-guide.md), protected-date
restrictions, [terrain method](terrain-guide.md), [grid tests](bradmoor-grid-plan.md),
[station clocks](recheck-guide.md) and compiled storage audit. This
study uses the single registered 45 m grid with all five approaches.
It retains the original single reach at the Montezuma Wetlands project.
The independent western stations are outside its comparison.

## Prepare

Reproduce the dated elevation checks, mapped vegetation and geometry
digests. Keep the default gate inputs untouched. The original research
environment supplies the six checked warm starts and two hydraulic
archives. Use a private work folder, shared read-only model inputs and
an empty prefix for all new output. Keep the earlier pressure and
gate references in place. Run inside the study directory.

```sh
python -Bu water45.py geometry
for c in oct03 aug19 nov02
do
    python -Bu water45.py "$c" bank45 deep45 reed45
done
python -Bu score45.py pilot
```

The water solver represents each opening with one 45 m face. Grid
eligibility and the true water-surface extent do not establish actual
hydraulic width. The three scenarios test two admissible lower bounds
on bed level, then a separate vegetation sensitivity on the shallower
bound. Every nominally open approach must exchange water. Read the
activity, face transport, wet cells, minimum concentration, storage
and residuals separately. A large gross volume is possible in a tidal
flow with little net exchange. No island salinity observations were
introduced.

## Conditional extension

Advance only profiles approved in `grid45-admission.json`, which requires
mean improvement and joint pressure and discharge improvement on at
least two pilot dates. If none qualifies, do not run the extension.
Use Python here only to read the recorded decisions.

```sh
for a in $(python -c 'import json; print(" ".join(k for k,v in json.load(open("grid45-admission.json")).items() if v["pass_screen"]))')
do
    for c in sep03 oct18 nov19
    do
        python -Bu water45.py "$c" "$a"
    done
done
python -Bu score45.py review
```

The six-start score reads the stored admission record again and
checks exact agreement with recomputed pilot outcomes. Comparator
water and pressure timings use the same quarter-hour matches at Hunter
Cut, Beldon and National Steel. The baseline here is historical HYDRO
for these three monitors. It cannot show a change from Sturgeon at a
location that was previously unsampled. The salt comparison uses
the original Sturgeon control with identical dates, plus persistence
and the paired QUAL subset. The November 19 archive extension and
the separate Beldon EC sensor are post-run checks. Neither changes
the original decision. All boundaries still come from retrospective
reconstruction. These results cannot establish prospective skill.
