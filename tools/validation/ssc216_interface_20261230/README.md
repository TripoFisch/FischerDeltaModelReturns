# Sediment retained at a vertical interface

Read the [registered plan](protocol.md) and [results](results.json). This archived computation tests a possible physical explanation for the effect of delaying deeper material. The [earlier filter](../ssc216_retention_20261230/README.md) stored excess concentration outside the transport calculation. The [terrain check](../ssc216_section_20261230/README.md) found no spare connected lower volume of that magnitude. This test adds no water and imposes no time lag borrowed from the earlier large-volume trial.

## Calculation

The incoming concentration forecast is the two-height average from the prior wake study. Let Q be the positive incoming discharge in cubic metres per second, and let D be the positive part of the difference between lower and upper concentrations in mg/L. For each 300-second step, the interface receives Q D Δt / 2000 kilograms. Subtract the same mass from the water entering ordinary transport. The inlet area and volume are the actual hydraulic values for that step. Transfer released sediment to the first wet cell at the mouth of 441 after the transport step, before the regular exchange with the bed.

The interface starts empty at issue. Excess grains move into a second finite store when they settle. The tested erosion rate uses the same parameters as the original bed, with a local friction velocity from the comparison law in the [seasonal current study](../bay_bed_density_20261229/README.md). The erodible quantity is capped by the mass already in this second store. There is no second background stock. The two inventories use the same physical bed area for the rate calculation, so any grain-size interpretation would need a competition law for that area. Friction memory starts from rest at issue, which also leaves a possible short spin-up error.

To integrate competing exits with combined rate k, use x = k Δt. Of the material present at the start of the step, the fraction retained is exp(−x). Of an input supplied uniformly over the step, the fraction retained is (1 − exp(−x)) / x. The limiting values at zero rate are one. Split the exits in proportion to the mobile and settling rates. A test of extremely fast simultaneous losses found cancellation when forming the tiny remaining fraction as one minus the exited fraction. The implementation evaluates both retained terms directly. The 24 replays were repeated after correcting the numerical expression.

The two density indicators are based on earlier paired readings alone. Only the final origin had both indicators by collection time. The first two use neutral fallback. At the final start the lower sensor was warmer on average, so the cold-water limit does not act. The conductivity contrast acts as a density proxy. The calculations keep forecaster receipt limitations explicit. This is a diagnostic replay on revised water and measurement archives.

## Accounting and tests

At issue, every candidate has exactly the same water and bed state. During each interval the following balance includes storage in basins, the original network, the original bed, the excess grains in suspension and their separate settled stock.

~~~text
initial mass + direct inflow + intercepted load
  = final mass + all external exports
~~~

Grain transfer to the active transport is internal. A release during ebb can return upstream on the next flood. Only the integrated stage-boundary export from the regular transport is counted as actual export to sea. Evidence includes all such exports, paired error scores, all 17,745 optical estimates and 13 station-periods with a last-reading forecast. Program names map to the methods as follows.

- both is the original model with constant future inlet sediment.
- wake and plain are the two-height forecast without any extra storage. Their fingerprints must match.
- toponly, parcels and longer are earlier diagnostic comparisons. The first omits an observed layer and the latter two lack a demonstrated spare water volume.
- transit, stirring, settling, attached, thermal, saline and combined implement the registered alternatives.

## Offline reproduction

Use the original [trusted inputs and environment](../ssc216_memory_20261230/README.md). Complete the [earlier retention replay](../ssc216_retention_20261230/README.md) in the same private MODEL directory first. This supplies its baselines and sets the needed Python module paths. Do not open third-party pickles. The trusted digests are checked before loading.

~~~sh
V=tools/validation
D=$V/ssc216_interface_20261230
export PYTHONPATH="$D:$V/ssc216_watercolumn_20261230:$V/ssc216_retention_20261230:$PYTHONPATH"
python -B -m pytest -p no:cacheprovider -q "$D/check_interface.py"
for day in 10-18 11-02 11-19
do
  python -B "$D/interface.py" "$W" "$ARCHIVE" "$MODEL" "$day"
done
python -B "$D/evaluate.py" "$MODEL" "$OBS" "$OUT/interface.json"
cmp "$D/results.json" "$OUT/interface.json"
~~~
