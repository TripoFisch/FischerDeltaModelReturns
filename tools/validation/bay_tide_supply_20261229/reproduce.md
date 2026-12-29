# Replay instructions

## Public checks

Run `python quickcheck.py` in this directory with Python 3.13. Compare stdout to [checks.txt](checks.txt). This needs no field archive. It checks LF-normalized code and plan seals, verifies support and daily sums of squares, recomputes the acoustic mean and shear energy identity, checks counts, and summarizes all arms from the published scores. The checks do not reconstruct acoustic or conductance series.

## Source data

Use the earlier tree at f407f1dbcaf385bf130a9992762c0899e832f061 and this directory. Set RESEARCH to a new isolated work root. VAL is the absolute source path to tools/validation, PRIOR is its bay_forecast_layers_20261229 subdirectory. See [input index](inputs.json) and [profile reconstruction](../bay_forecast_layers_20261229/reproduce.md). Follow the earlier instructions through cutoff and prior hybrid generation. Only the below seven decoded rows are read by the forecast experiments. Their input checksums must agree with [the source fingerprints](../bay_forecast_layers_20261229/cutoff.json). Reuse original meters and exact library versions. A new provider revision is a separate run.

For the regional transfer obtain the authorized historical warm and observation archives or reproduce them using the [earlier channel study](../bay_channels_20261229/reproduce.md). Only oct03, oct18 and nov02 are required. Match the four files per case against [Port receipts](port-predictions.json). The private files under hypothesis/CASE are CASE-warm.json and CASE-truth.npz. The corresponding observed and margin arrays are under the two VAL paths checked in [port.py](port.py). The public summary-only check remains possible without access to private inputs. The study deliberately does not open the competitor package.

## Numeric pass

Use Python 3.13, NumPy 2.5.5 and the spatial and native dependencies pinned by the earlier forecast study, one BLAS thread. Create an empty directory and copy the scripts from here into its out subdirectory. Do not copy generated reports over the canonical evidence.

```sh
export ST="$RESEARCH/build/tide-supply"
export PRIOR="$VAL/bay_forecast_layers_20261229"
export PYTHONPATH="$ST/out:$PRIOR:$VAL:${PYTHONPATH:-}"
export OPENBLAS_NUM_THREADS=1 OMP_NUM_THREADS=1 PYTHONDONTWRITEBYTECODE=1
mkdir -p "$ST/training" "$ST/target"
for role in training target; do
 for name in 2021-08-CM24 2021-08-TOL 2022-01-CM24 2022-01-CM31 2022-01-TOL 2022-08-CM24 2022-08-CM31; do
    cp "$ST/../forecast-layers/$role/$name.npz" "$ST/$role/"
 done
done
g++ -std=c++17 -Wall -Wextra -Werror -O2 -fPIC -shared -x c++ "$VAL/bay_stratification_20261229/supply.cpp.txt" -o "$ST/supply.so"
g++ -std=c++17 -Wall -Wextra -Werror -O2 -fPIC -shared -x c++ "$VAL/bay_stratification_20261229/stack.cpp.txt" -o "$ST/stack.so"

cd "$ST/out"
python clocks.py
python stage.py clocks
cp clocks.json paired.json
for m in resolve reservoir coherence translation delayed
do
    python "$m.py"
    python stage.py "$m"
done
python port.py
python portscore.py
cp port.json portscore.json
python envelope.py
python envelope.py score
python delay.py
python delay.py score
```

Keep original outputs and hashes for cross-checking. The profile forecast uses a target-file read guard and fresh interpreter for scoring. The regional issue step reads only labels from the verification archive and checks source file hashes. It selects only prelaunch values from the combined history, generates the clock and commits predictions to a digest. The verification step opens observations later. In the delay replay, the chosen model is already informed by the three reported results. No new forecast-selection claim is possible.

[First clock source](first_clock.py) and [early stage source](first_stage.py) document an import conflict before a profile comparison. Use the package-qualified imports in the corrected scripts. [Initial delay attempt](lag.py) indexed a midpoint series excluded from its output dictionary, so it stopped before scoring. [Corrected delay](delayed.py) skips that field. For Port Chicago [the original verifier](port.py) stopped on missing held observations. [The correction](missing-hold.md) retains the original prediction receipt and [new verifier](portscore.py). Use the executable sequence above. Check source seals with the public script on the original evidence. Machine-dependent least-squares differences may change the trace hash, so compare reported scores with appropriate precision as well as checking each new run against its own frozen predictions.
