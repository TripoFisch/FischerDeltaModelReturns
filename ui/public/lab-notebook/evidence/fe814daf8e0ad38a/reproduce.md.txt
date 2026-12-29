# Reproducing the Thermalito pulse study

Run `python -B verify_final.py public` with assertions enabled, standard Python and an LF checkout. This checks the complete receipt and the six separately registered local plan hashes. The numerical recheck used an isolated copy and `guest` mode, which checks every computational artifact, input, package and dependency without requiring separate host plans.

The primary [pre-analysis seal](pre.json) contains the nine initial plans, code, geometry and tests. [The summer choice](chosen.json) predates acquisition of late-season measurements. [The main results](evaluated.json) retain failed gates. The capacity comparison was registered separately as recorded in [the design](design.md). Four more local registrations linked in [the follow-up seal](supplement.json) preceded the new forecast sensitivities on known windows. The oxygen recovery check follows those scores and links its own [plan](recovery-plan.md). The [formatting ledger](formatting.json) preserves the original sealed lines before import sorting, explicit closure binding and receipt verification in the delivery copy. All five numerical follow-up files must match their original digests. In the gap reports the field `extra` contains results for extra launches where present and an empty list otherwise. The exact dates and reconstruction check are in [the recovery file](recovery.json).

For an offline numerical replay, work only on a disposable copy. Use the matching native extension and packages in [the receipt](receipts.json). Obtain the exact water-quality files listed in each audit receipt, the six matching late-season receipt sidecars and the original aerial file described in [the imagery record](../bay_feather_oxygen_20261229/imagery.json). [CDEC and DWR terms](https://water.ca.gov/Conditions-of-Use) apply to the data. Raw images and measured time series are outside this public collection. The query script is for provenance. Newly downloaded records can change. Check all hashes before replay and do not recreate the seals.

```sh
export VAL="$(cd .. && pwd)"
export OFRAW=/private/feather-outlets
export OXRAW=/private/feather-oxygen
export SCR=/private/scratch/pool-waves
export PYTHONPATH="$PWD:$VAL/bay_feather_outlets_20261229:$PWD/../../../python:$PYTHONPATH"
export OPENBLAS_NUM_THREADS=1 OMP_NUM_THREADS=1 MKL_NUM_THREADS=1 RAYON_NUM_THREADS=1
python -B verify_final.py all
python -B pw_source.py registry
python -B -W error pw_route.py
python -B -W error pw_eval.py tests
python -B pw_lock.py verify
python -B -W error pw_eval.py summer-2024
python -B pw_lock.py selected
python -B -W error pw_eval.py summer-2026
python -B -W error pw_eval.py fall-2024
python -B -W error pw_eval.py fall-2026
python -B pw_lock.py transfer
python -B pw_follow.py verify
for z in summer-2024 summer-2026 fall-2024 fall-2026; do python -B -W error pw_follow.py "$z"; done
python -B -W error pw_recovery.py
python -B verify_final.py all
```

The launch clock uses CDEC stamps with a fixed UTC minus eight hours for the primary test. The civil sensitivity shifts by an hour and holds back the last hour. The embargo sensitivity holds back only the last hour. These are archive assumptions. Historical posting time and later edits remain unknown. The original hourly samples retain one value per exact station, sensor and time, reject conflicts and preserve flags. Daily means require 18 paired hours and exposure checks require complete days. The standalone oxygen diagnostics retain the raw low measurements independently of the original paired temperature screen.
