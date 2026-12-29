# Reproducing the pressure experiments

Use the original gate, terrain, clock, and pressure-path studies in the
[validated environment](recheck-guide.md). Only the archived settings
apply. Do not pass the alternative gate schedules to this driver. The
two activation masks and all the channel distances are fixed by the
[pressure plan](marsh-delay-plan.md). The earlier Bradmoor grid and the
subsequent 2024 vegetation map remain separate experiments. The map
was unavailable when the five trial openings were placed.

```sh
python -Bu pressure_cases.py geometry
for c in oct03 aug19 nov02
do
    python -Bu pressure_cases.py "$c" sections bend rim north
done
for a in sections bend rim north
do
    if python -Bu pressure_results.py admit "$a"
    then
        for c in sep03 oct18 nov19
        do
            python -Bu pressure_cases.py "$c" "$a"
        done
    else
        # 12 denotes a failed physical screen. Stop on a numerical or input error.
        test "$?" = 12 || exit 1
    fi
done
python -Bu pressure_results.py pressure-final
python -Bu pressure_all.py
python -Bu beldon_check.py all
```

Admission required simultaneous improvements in the mean absolute
phase error and flow RMSE on the same two or three pilot dates, and
better arithmetic means of each measure over the three dates. The
three evidence files for advancing arms record the same gate used
by the final summary. No averaging across unsupported gauge windows.
The script retains all per-site band metrics and all failures.

**Interpreting the evidence.** Phase is a relative lag in minutes on
the principal lunar semidiurnal tide, compared to the series measured
at Collinsville. A positive lag means later. The pressure metric for
one date is the mean of two absolute lag errors, at National Steel and
the marsh face of the main control structure. It differs from absolute
stage RMSE and the error in an individual tide's high-water time.
Phase at the river-facing side remains available as an alternate
observation, without changing the salinity station. Water levels in
the raw monitor remain in feet. The discharge comparison uses m³/s and
the original conductivity stations use µS/cm.

The explicit restoration uses the existing two-dimensional wetting,
flow and tracer routines. The five monitor faces are the five final
boundary connections. Signs are converted to positive into restored
storage. Compare the five-minute sum of their volumes to the inventory
change, accumulate absolute differences and divide by total gross
exchange. The original terrain volume and initial salt transfer are
tracked separately from incoming water. The measured station replays
cannot verify each passage or the condition of every grid cell.

These experiments reuse a private pre-transfer cache only after checking
its digest, package, time and calibration conditions. Reproduce the original
control first. Never import someone else's serialized solver history.
The preliminary in-memory review wrote the wrong intermediate path for
a river-flow summary and stopped. The normal driver keeps each generated
flow summary adjacent to the check that uses it. The final score and
all verdicts come from the normal driver.
