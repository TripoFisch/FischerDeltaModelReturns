# Reproducing the Decker Island checks

Use a disposable copy of Sturgeon 2.1.3 at `d4fb95abab589f11f09d7b3989f2552fe0bf83df` with the source snapshots and guarded restart in [the preceding study](../bay_hybrid_20261228/reproduce.md). Restore the previous station archives and geometry using [the earlier slough procedure](../bay_slough_physics_20261228/reproduce.md). Check [the earlier terrain and replay receipts](../bay_tidal_reach_20261228/receipts.json) and this study's [receipts](receipts.json). These cases were all open for development. Keep the protected reserve closed.

## Read existing evidence

The [summary](README.md) links to [scores](scores.md), [field notes](field.md) and [the clock diagnosis](clock.md). Files named by case and ending in `-predictions.npz` contain the original UTC seconds `t`, the observed Emmaton series `observed`, the pre-issue hold value `hold` and predictions keyed by trial. Units are µS/cm. Arrays with suffix `_bank` have two columns, upper then lower on the left side. The `pier_bank` pair uses the registered coordinate. The `-stage.npz` files give five-minute storage levels for 495 with the initial value included, paired Decker opening flows into the reservoir in m³/s (north then south), and its existing volume in m³. The stage is the level inferred from storage in the channel, not a gauge reading.

Each `-scores.json` contains the 43 gauges under every original mask and a flag for the eight excluded sites. The reference labelled `prior` is the guarded single-section projection on 495, with the same water in every trial. `-effects.json` retains all interval tests including adverse station changes. The `-paired.json` files contain matched QUAL errors and perturbations. `-qual.json` keeps both the seven- and five-station summaries. `-decisions.json` reports the mechanical tests. The dated notebook entries include the physical checks and final decisions. A nominal pass is not deployment.

## Full rerun

The dedicated research guest used two isolated jobs at most, one CPU and at most 2 GiB per job, with no network during the numerical steps. The scratch path is `RESEARCH`, with the repository at `src`, a private `build`, `native` and an `input` directory. Restore both original hydraulic packages read only, the original extension, terrain archives `dem.zip` and `extract.zip`, and the six newly prepared private states under `hypothesis/CASE`. Follow the [water preparation guide](../bay_franks_20261228/reproduce.md). Never open a serialized restart received from another machine or an untrusted source.

Set up the paths from [the previous run](../bay_hybrid_20261228/reproduce.md), with the same values for `RESEARCH`, `ROOT`, `VAL`, `POOL`, `FORK`, `SHAPE`, `TIDAL`, `FR`, `WD`, `TR` and `OLD`. Use the grouped copy of the pinned transport limiter. All generated files go to this scratch copy, never to a previous study.

```sh
export HY="$VAL/bay_hybrid_20261228"
export SS="$VAL/bay_decker_20261229" DK="$RESEARCH/build/decker"
export OMP_NUM_THREADS=1 RAYON_NUM_THREADS=1 OPENBLAS_NUM_THREADS=1 MKL_NUM_THREADS=1
export PYTHONPATH="$SS:$HY:$OLD:$TR:$WD:$FR:$VAL/bay_exchange_20261228:$FORK:$SHAPE:$TIDAL:$ROOT/python:$RESEARCH/native:$VAL"
mkdir -p "$DK"
python -B "$SHAPE/group_limiter.py" "$ROOT/python" "$RESEARCH/build/grouped"
export PYTHONPATH="$RESEARCH/build/grouped:$PYTHONPATH"
export CASES="aug19 sep03 oct03 oct18 nov02 nov19"
cd "$SS"
python -B terrain.py $CASES
python -B high_water.py
python -B high_water.py moving anchored
python -B arrival.py
python -B ownership.py
python -B decker_marsh.py
python -B -m pytest -q -p no:cacheprovider test_decker.py
```

Generate the grouped directory only once in a fresh scratch area. The special two-volume experiment uses a second copy with two hooks at the exact native donor and receipt steps. See [the two hashes](engine.json). The guard around the initial copy was tightened before the trial to distinguish the unchanged variance diagnostic from two physical fluxes. To avoid a name collision with an older `arrival.py`, load the local arrival module before opening each warm start. The first launcher without that explicit import stopped before any front calculation.

```sh
for c in $CASES
do
    python -B run_decker.py "$c" baseline partition memory flat
    PYTHONPATH="$DK/engine:$PYTHONPATH" python -B run_decker.py "$c" nullpool split tide
    python -B run_decker.py "$c" pressure stable straight
    python -B run_decker.py "$c" fixed convey wet wideflow widewet anchored
    python -B -c 'import arrival,runpy; runpy.run_path("run_decker.py",run_name="__main__")' "$c" frontnull across deep combined
    python -B run_decker.py "$c" uniform axial separate stratified
done
python -B evaluate.py pier marsh pressure margin banks front counter
python -B position.py
python -B clock_audit.py
```

Each case opens only the local cache regenerated in this workspace. The control loader checks the issue, end, source and water receipts before starting. Every transport advance uses the unmodified hydraulic archive. Independent conservation and observation tests are in [test_decker.py](test_decker.py). The sampler at the alternative confluence volume coordinate was not run. Reproducing [ownership.json](ownership.json) is the final completed step of that plan.

## Exact intermediate verification

An optional private archive `decker-20261229.tar.gz` contains the 174 generated prediction files from `build/decker`, without source packages, personal data or restart states. See the hash, size and per-file names in [receipts.json](receipts.json). It is separate from the repository. Check every name and digest before using an archive. Its absence does not prevent reading the supplied reports. Recreate it after the commands above.

```sh
(cd "$DK" && tar --sort=name --mtime=@0 --owner=0 --group=0 --numeric-owner -czf decker-20261229.tar.gz -- *.npz)
python -B evidence.py
```

Programming checks followed the run. The study scripts were formatted, imports organized and dictionary literals standardized. The [check record](checks.txt) reports the numerical tests and the repeated scoring and geometry checks. A validation copy in scratch needed the six previously generated partition receipts to verify the neutral tolerance. Supplying those files left the original trial data intact.

The compact traces and all score reports can differ at the byte level under different numerical or compression libraries. Check trajectories, eligibility and source metadata before interpreting such differences. Whole-system reruns require the private input packages. All claims here are retrospective and restricted to these six windows.
