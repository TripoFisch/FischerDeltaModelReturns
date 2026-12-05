# Coastal join compatibility follow-up

Read [RESULTS.md](RESULTS.md) for the complete outcome: local necessary bounds
pass, but the single globally regularized candidate remains rejected. Four
gradient failures moved to another time window rather than disappearing.

`plan.json` freezes the local diagnosis; `global-plan.json` freezes the one
global objective experiment. `operational-amendment.json` corrects only the
compute slice name. `local_bound.py`, `global_method.py` and their manufactured
tests contain the numerical methods. The probe scripts retain all declared
points and original gates; `summarize.py` reproduces the matched comparison.

No production model, UI, deployed field, boundary forcing or observation was
modified. `evidence/manifest.json` binds the exact sources, full outcomes,
independent audits and executable reproduction material.
