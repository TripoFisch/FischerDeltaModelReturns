# Ambient pool movement through continuous mapped water

Use Python with the scientific dependencies in the preceding shoreline audit, Rust 2021 and Node 22 with type stripping. Use an empty temporary output directory for OUT. Set ARCHIVE to the directory holding the read-only published geometry identified in the [original pool receipts](../water_support_20261230/inputs.json). Each file must be in a region subdirectory named for its reach, such as columbia/tidal.json. The replay stops on any mismatch. Data credits remain in the regional maps and [earlier study](../water_support_20261230/replay.md).

```sh
A=tools/validation/shoreline_collection_audit_20261230
B=tools/validation/shoreline_bank_filter_20261230
C=tools/validation/shoreline_pool_replay_20261230
export PYTHONPATH="$B:$A"
mkdir -p "$OUT/walk"
rustc --edition=2021 -O "$A/packet.rs" -o "$OUT/packet"
python "$B/merge.py" "$OUT"
python "$B/check.py" "$OUT" "$OUT/packet"
cmp "$B/safety.json" "$OUT/safety.json"
python "$C/patch.py" "$OUT/walk"
python "$C/compile.py" "$OUT/walk"
node --experimental-strip-types "$C/replay.mjs" "$OUT/walk" "$ARCHIVE"
python "$C/independent.py" "$OUT/walk" "$OUT/packet"
cmp "$C/receipt.json" "$OUT/walk/receipt.json"
cmp "$C/independent.json" "$OUT/walk/independent.json"
```

Edits give zero-based half-open intervals of source segments to omit, followed by new exposed lines. Invalid components retain all their edges. Both hashes cover little-endian float64 packet bytes. Other byte orders keep the original packet.

Each seed has two samples alternating within each pool. Pairs of counts list the original guard then the candidate. The more field counts steps on the candidate path that the old guard would have blocked at the same position. Net movement also reflects later divergence. We test the entire line of every newly allowed step against the combined valid map. Starts outside mapped water are counted separately and excluded. Cost is elapsed milliseconds to hash, decode and apply an edit in memory. It excludes the download and varies by run.
