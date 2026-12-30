# Traveling sediment reserves

The [protocol](protocol.md) describes a test of a temporary lower layer. Freshly settled material can move before it joins the exposed bed. Water continues to be carried only by the original model. This validation adds a finite transport path for grains. A grain reaching a cell boundary must have an outward water flux there. Flow through a gate, a different node, an outside water source or a storage pool never supplies an unmeasured extra mass.

Within the temporary inventory the transfer fraction uses one minus an exponential survival fraction over the donor residence time. Closed confines motion to a channel. Cross and pulse allow connections to the actual neighboring channels, respectively using friction speed and its part above the erosion threshold. A suffix 2 denotes two successive transport sweeps. Each directed transfer is also recorded at the receiving end. Multiple crossings contribute repeatedly to gross movement. Compare the local net transfer separately.

## Offline reproduction

Use the [event environment](../ssc216_old_river_20261230/README.md), W with the original locally generated water objects and an empty private MOBILE_RUN. The prior [ordinary delayed-release result](../ssc216_wake_bed_20261230/results.json) must be present. Do not substitute untrusted hydraulic files. No code or data on the active service is modified.

~~~sh
MOB=$V/ssc216_mobile_bed_20261230
export PYTHONPATH="$MOB:$V/ssc216_wake_bed_20261230:$PYTHONPATH"
python -B -m pytest -p no:cacheprovider -q "$MOB"/check_*.py
for d in 10-18 11-02 11-19
do
  python -B "$MOB/movable.py" "$W" "$MOBILE_RUN" "$d"
done
python -B "$MOB/score_transport.py" "$OBS" "$MOBILE_RUN" "$OUT/motion.json"
cmp "$MOB/results.json" "$OUT/motion.json"
~~~

The reproducible precision control represents two recipients in a 1-to-2 discharge split. Calculating their normalized fractions in the archived single precision loses the transfer identity at the requested tolerance. The calculation promotes only the normalization inputs before division. This is a repair to the experimental mobile-layer implementation. It does not change the production solver or archive.
