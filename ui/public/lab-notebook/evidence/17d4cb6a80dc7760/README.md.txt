# Reproduce the offshore coordinate check

Use a separate source tree at commit `09d0fc6902d93c6a4c104b9246afa9932ac7e137` and a copy of this study directory. For replay after integration, keep the study folder outside the source tree and set the study path below to its absolute path. This pins all support code to the same revision. Run from the checkout root with its test environment, including h5py, NumPy, pytest and the native module. The machine can be offline. Only synthetic subsets and scratch copies are needed. The frozen inputs and check schedule are in [design.md](design.md).

```sh
set -eu
study=tools/validation/heat216_coordinates_20261230
scratch=$(mktemp -d)
mkdir "$scratch/control" "$scratch/candidate"
git show 09d0fc690:python/fdmr_runner/sea.py > "$scratch/control/sea.py"
patch --batch --silent -o "$scratch/candidate/sea.py" "$scratch/control/sea.py" < "$study/candidate.patch.txt"
for arm in control candidate
do
  TMPDIR="$scratch" python -B "$study/probe.py" "$scratch/$arm" "$scratch/$arm.json"
  cmp "$scratch/$arm.json" "$study/$arm.json"
done
```

The control intentionally reports 26 pytest failures. The probe expects a failing run for this arm and requires every test to pass for the candidate. It checks the source hashes and imports the temporary sea module directly. Each process uses its own temporary synthetic data root. Two geographic tests are deselected because this exercise covers the hourly data path only. Raw pytest identifiers for the study can depend on the working tree. Reports use the test filename and case name.

The two reports include the exact package versions used here. If those differ locally, compare the case maps separately before attributing any difference to behavior. The two reports contain no generated water fields. All forecast hours are relative to the fake toolbox start. The older publication remains the fallback until recovery.
