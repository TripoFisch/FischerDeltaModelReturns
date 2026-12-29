# Numerical controls and vegetation at Sherman Lake

Use the setup, paired measure function and calibration caveats in [directions](directions.md). Rebuild the unchanged control with coupled.py on the archived release before any variant. Each nonlinear hydraulic test needs its own process. For the stripped channel and the stabilised valve tests, use the previously registered development-only valve source generator and a separate disposable build. Begin in the study directory.

```sh
python -B marsh_build.py
cd "$SCR/split/build/valve"
export CARGO_TARGET_DIR="$SCR/split/target"
export CARGO_BUILD_JOBS=1
cargo build --release --locked --offline -p fdmr-py > "$SCR/build-split.log" 2>&1 || { tail -16 "$SCR/build-split.log";exit 1; }
cp "$CARGO_TARGET_DIR/release/libfdmr_py.so" fdmr_py.so
cargo test --release --locked --offline -p fdmr-math --lib > "$SCR/test-split.log" 2>&1 || { tail -15 "$SCR/test-split.log";exit 1; }
tail -4 "$SCR/test-split.log"; sha256sum fdmr_py.so crates/fdmr-math/src/saint_venant/mod.rs
cd "$BAY"
export PYTHONPATH="$SCR/split/build/valve:$PYTHONPATH"
for c in $CASES
do
  for a in unity minref min301 minboth strip301 stripboth
  do python -Bu strip_trial.py "$c" "$a"
  done
  for a in unchanged narrowlake widelake
  do python -Bu axial.py "$c" "$a"
  done
done
measure reedcore water unity minref min301 minboth strip301 stripboth
COMPARE=minref measure corepair water unity minref min301 minboth strip301 stripboth
measure linkwater water minref unchanged narrowlake widelake
COMPARE=minref measure linkpaired water minref unchanged narrowlake widelake
```

This study's build passed all 145 Rust math library tests, with no failures, ignored or filtered tests. The compiled extension had SHA-256 43143030924aa44fa4efcd73226926cb926e833b9785521c47688a04d61d734c. The altered module had SHA-256 0ed63efa916a0c94720e95ac5a90ac816eb5470cba9e4bb7ec24e43f1bd33c2d. Binary identity can depend on compiler and path. The unity check compares every time, prediction, hydraulic step count, control history, initial state, flux and volume with the original run. The minimum-law control is a numerical sensitivity check. It is not an operational law change.

Channel 301 alone and both 301 and 296 are changed in separate trials. The vegetation scenarios first increase Manning resistance, then separately change effective flowing area while preserving wet storage. The axial trials move a share of the three lake cross sections from 297 to 281 by relative length. The salt transfer follows the same share. Uniform surface elevation preserves the total storage curve, but unequal starting surfaces can change actual water inventory. Read the water and scalar diagnostics before the score.

## Other tests on fixed hydraulics

Restore the ordinary environment with no valve override. For the connecting routes and inventory tests, enable the hybrid library as in [directions](directions.md).

```sh
for c in $CASES
do
  python -Bu selective.py "$c" selectzero outlets lee thorough outorder leeorder endonly
  python -Bu exhaust.py "$c" off passage gross sharedpass sharedgross reversal
done
measure island fixed selectzero outlets lee thorough outorder leeorder endonly
measure recovery fixed off passage gross sharedpass sharedgross reversal
```

Start again from the ordinary release extension to test missing information at issue.

```sh
group="halfstall longstall hourly halfhour weighted calhigh callow lastgap"
for c in $CASES
do python -Bu issue_stress.py "$c" $group
done
measure availability fixed $group
python -B challenge_holds.py
```

The challenged holds use the same last available value as the perturbed analysis. The primary reference remains the unmodified last available value at the original timestamps. The scale stress multiplies the input by 1.03 and 0.97. These are hypothetical perturbations, with no attribution to the actual sensors. The stress tests do not change any target readings.

## Connected paths

Run `python -B second_mouth.py` followed by `python -B independent_path.py` after the two dated Sentinel-2 scenes and the terrain are staged as in [the source guide](reproduce.md). A shortest wet path crossing an existing model line can duplicate an already represented route. Compare the added distance when the existing route is excluded at increasing radii. An optical connection alone does not establish navigable depth or a flow split.
