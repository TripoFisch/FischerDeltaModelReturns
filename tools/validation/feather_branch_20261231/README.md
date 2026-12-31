# Reproduce and verify the independent branch lock

## Replaying this registration after the station catalog change

Run `python tools/validation/river_source_integrity_20261231/replay.py feather` from the repository root with the model dependencies and pytest installed. The helper exports the registered revision to a temporary directory and checks each recorded hash. A direct run against the later station reader deliberately fails the integrity check.

For an actual historical scoring run, make a separate checkout with `git worktree add --detach ../river-replay 4f1bd0c0d79e63fe02743f35cab918ae3843e292` and use the instructions below in that directory. Keep the input archive and receipts read-only.

This protocol adds a separate prediction for the same hydrologic event as feather_forward_20261231. It does not replace or rescore that earlier study. Require a private immutable copy of the original inputs, first issuance and first forecast. The verification window starts only after this additional lock. Work from the repository root with PYTHONPATH set as in the first study. Never commit any raw archive or numerical forecast.

```sh
study=tools/validation/feather_branch_20261231
python "$study/test_branch.py"
python "$study/rehearse_branch.py" "$store" "$private/branch-prior-one" "$private/branch-dry-one"
python "$study/rehearse_branch.py" "$store" "$private/branch-prior-two" "$private/branch-dry-two"
```

The rehearsal reconstructs a December 30 launch with temporary source receipts. The numerical forecasts must be identical on both runs. Their references to the previous lock include its separate timestamp, so complete payload hashes differ. Registered source digests must match the repository files byte for byte.

The original paired forecast must already be sealed and must reproduce on the same inputs. The test is blocked on a failed check. Only the following private command may create the additional lock before 08:00 UTC on 31 December.

```sh
python "$study/lock_branch.py" "$issuance" "$preissue" \
    "$private/locked-0620" "$private/branch-0620"
```

Preserve the new receipt and its forecast digest separately. Keep the body private. At a later completed 12-hour interval obtain a fresh observation snapshot. Use its UTC Unix second and a new result path for every verification. Do not pool the event with the first study.

```sh
python "$study/verify_branch.py" "$private/branch-0620" "$forecast_digest" \
   "$snapshot/fdmr.sqlite" "$through" "$private/branch-results-$through.csv"
```

The script scores the new alternatives and original controls only at the same elapsed downstream observations. Read each printed decision with its available support and actual first and last observation times. A pass would merit further independent testing. The private and public clocks are different, and the uncovered start and tail do not count toward accuracy.
