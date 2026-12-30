# Does a change at Turner help the northern Delta?

Start with the unchanged model. Restore the vertical momentum calculation from
the [Turner study](../turner_shear_20261230/) without fitting any new constants.
Compare on the northern forks, examine whether the tide or a slower process
is responsible, then try two different vertical profiles on both groups.

## How to read the comparison

[The table](table.txt) shows discharge RMSE in cubic metres per second.
The first two columns after the counts come from the same hydraulic inputs.
Only that pair isolates the effect of vertical momentum. DSM2 and the earlier
Sturgeon control are archived replays on matching gauges and times. The two
Sturgeon controls already disagree at Freeport. The difference from DSM2
includes the effects of other changes and possible differences in forcing.

Each issue starts at 08:00 UTC on 3 September, 3 October or 2 November 2026.
Each target falls 15 minutes to 14 days later. A station needs 1,008 of
1,344 complete quarters and observations in both weeks for that issue.
Thin counts are shown for context. Pool squared errors before taking a
square root. The sum compares three simultaneous branch flows at Sutter,
Steamboat and the Sacramento above the Delta Cross Channel. This is a check
on total supply. It is neither a separate gauge nor a full storage balance.
A timestamp hold uses the final measurement within six hours up to issue.
A receipt hold additionally requires evidence that it arrived by issue.
The archive offers no such receipt and has no matched stage readings here.
For dates and weeks see [paired results](paired.json) and [pooled results](pooled.json).

## Diagnostic and alternatives

The [decomposition](../delta_shear_attribution_20261230/parts.txt) preserves
gaps. QR assigns squared error first to the mean, then a linear trend, then
daily and twice daily harmonics and finally the remainder. On a short record
the order matters. This cannot identify phase, forcing or instrument error
on its own. Strict crossings require adjacent nonzero samples of opposite
sign. Direction stress excludes slack across all three series at once.
Neither an artificial 5% scale error nor omitting a start measures instrument
accuracy. Absolute discharges are never shifted or rescaled for grading.

The [second comparison](../delta_shear_alternatives_20261230/table.txt) uses
a normalized one-seventh power profile and, independently, a limit on the
depth reached by turbulent diffusion over a tide. On relative height y,
u = (8/7)y^(1/7) has mean one and variance 1/63. For penetration fraction
f = min(1, sqrt(2K/omega)/H), the second hypothesis scales the original
contrast by 1 - (1-f)^2 and uses the diffusion time over fH. These are
testable closures. We have no velocity profile observations here.
See [northern fork results](../delta_shear_alternatives_20261230/pooled.json)
alongside the Turner checks. No method passed both groups.

## Reproduction

From the research checkout with the original Turner caches and the pinned
seasonbend simulation and sensor archives, use the following commands.
Keep intermediate station series in a private working directory. No new
measurements or protected dates are needed. The tables are development
diagnostics using historical inputs, including full-window summaries.

```sh
D=tools/validation/turner_shear_20261230
P=tools/validation/delta_turner_pressure_20261230
T=tools/validation/delta_turner_transient_20261230
M=tools/validation/delta_turner_maps_20261230
export PYTHONPATH="$PWD/$D:$PWD/$P:$PWD/$T:$PWD/$M:$PYTHONPATH"

U=tools/validation/turner_shear_guards_20261230

F=tools/validation/turner_routes_20261230

R=tools/validation/turner_storage_scope_20261230

export PYTHONPATH="$PWD/$F:$PYTHONPATH"
J=tools/validation/delta_shear_transfer_20261230
A=tools/validation/bay_miner_seasons_20261227

K=tools/validation/delta_shear_attribution_20261230
V=tools/validation/delta_shear_alternatives_20261230
export PYTHONPATH="$PWD/$J:$PWD/$V:$PYTHONPATH"
export PYTHONPATH="$PWD/$K:$PYTHONPATH"
mkdir -p "$L/broader" "$L/forks"
python "$J/fork_project.py" "$L/broader"
python "$J/fork_grade.py" "$L/broader" > "$L/broader/paired.json"
python -I "$J/fork_pool.py" "$L/broader/paired.json" "$L/broader/pooled.json" > "$L/broader/table.txt"
python "$K/attribution.py" "$L/broader" "$L/broader/parts.json" > "$L/broader/parts.txt"
python "$V/profiles.py" "$L/broader" "$L/forks" 08-19 09-03 09-18 10-03 10-18 11-02 11-19
python -I "$D/review.py" "$L/forks" > "$L/forks/table.txt"
python -I "$J/fork_pool.py" "$L/forks/paired.json" "$L/forks/pooled.json"
python -m pytest -q "$J/test_forks.py" "$D/test_shear.py" "$F/test_routes.py"
```

For an archive-free check, run fork_pool.py on paired.json with a fresh output
path and compare the resulting file with pooled.json. The Turner reviewer
can read the seven date summaries in the alternatives directory directly.
