# Radar geometry, timing and quality evidence

This study preserves the original failed 500 m requests and the separately declared
coordinate correction. It supplies an observation cohort and metadata, not a
current-model improvement. The model comparisons are in the separate
`bay_current_diagnosis` study; the original 2 km primary contest remains unchanged.

Download `evidence/manifest.json` and every listed `radar-intake-*.tar.gz`, verify
their SHA-256/byte sizes, and extract all parts into one empty directory. With
Python, NumPy and SciPy, run:

```
python extracted/source/reproduce.py extracted --output reproduction.json
```

The independent reproducer imports no acquisition or production decoder. It
directly decodes all 15 corrected NetCDF replies, verifies every normalized array
and NaN mask, checks native-axis identity, confirms that wrapping the 15 rejected
longitude arrays cannot recover their grid, independently parses all retained
time bounds and verifies the six historical processing-parameter records. It
does not access the network, reconstruct radial totals or compute a model score.

`initial/` retains failed replies, initial receipts, direct DAP axes/bounds,
historical metadata and the provider file catalog (including its first truncated
request). `coordinate_probe/` preserves the first corrected day; `corrected/`
holds all 15 accepted days, normalized arrays and exact executed source. `source/`
also includes portable current tools and a production decoder snapshot for review;
those are distinguished from the source frozen with each executed attempt.

The original acquisition commands are intentionally separate from offline
reproduction. A new provider response is a new intake and must not replace the
frozen evidence. No production adapter or model field is changed here.

After the experiment, current repository helpers were formatted for readability
and unused imports were removed. Their mathematical syntax trees are unchanged
apart from those imports. Executed source bytes and all evidence archives remain
frozen; the current reproducer was rerun against the same extracted packet.
