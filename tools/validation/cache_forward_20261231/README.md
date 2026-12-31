# Testing a new Cache Creek rise

This study is private. It never sends a numerical forecast to the public site. Use the same research checkout, an empty private output directory name and the immutable inputs identified in registered.json. The main input is the original verified release receipt and its read-only Bay ledger. The other input is the private historical track file from cache_signal_20261231. No current observation database enters forecast generation. Use Python 3.11 or later and NumPy.

```sh
v=tools/validation/cache_forward_20261231
python -BPs "$v/test_packet.py"
python -BPs "$v/rehearse.py" "$old_ledger" "$earlier_tracks" "$private/cache-rehearsal"
python -BPs "$v/seal.py" "$issue_folder" "$earlier_tracks" "$private/cache-0620"
```

The rehearsal is optional and checks the fixed historical archive only. The public-issue command accepts only the registered window, verifies every forecast input digest and refuses to overwrite a private packet. Retain the separate SHA-256 of predictions.json at seal time. The only public evidence from a successful seal is the receipt. A missed or invalid release stays unresolved. Never pass a historical rehearsal as a new issue.

After at least 12 hours from publication, use a closed observation database copied independently with timestamps and acquisition clocks. Supply the Unix time of that snapshot. Run again only on complete half-day updates and use new result files.

```sh
python -BPs "$v/score_cache.py" "$private/cache-0620" "$independent_digest" \
    "$snapshot" "$through" "$new_result"
```

Only exact measurements after both publication and the private lock enter the score. The first-day denominator still includes every forecast target in the 24 released hours. The full 14 days and day 14 end at the nominal start plus 336 hours. See the earlier cache_forecast_20261231 README for model names, units and historical context.
