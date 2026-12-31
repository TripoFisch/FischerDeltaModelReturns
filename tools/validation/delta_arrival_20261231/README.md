# Reproduce the Delta transfer

Use the original private station ledger and frozen input files. Put the repository Python directory and the following directories on PYTHONPATH under tools/validation. Each experiment directory has the suffix _20261231.

* delta_arrival
* salt_slow
* salt_provenance
* salt_vintage
* river_memory
* river_guidance
* river_response

Start at the repository root. The first stage uses only past snapshots, published trajectories and registered candidate files. The verifier opens observations later. Keep the frozen trajectory files private.

```sh
study=tools/validation/delta_arrival_20261231
python "$study/test_arrivals.py"
python "$study/launch.py" "$store/ledger/sf-bay-delta.sqlite" "$work/slow.jsonl" \
    "$work/response/family.jsonl" "$private/ec-transfer"
python "$study/verify_arrivals.py" "$private/ec-transfer" "$store"
```

All includes every eligible station. Connected selects stations for which the protocol names a sender. Active includes the smaller pre-outcome subset where agreement actually changes the trajectory. The phaseClock method shifts the local tide by one hour each way. Travel adds an upstream residual change using one estimated lag. Agreement requires consistent movement at three travel times. Unguarded and unguardedAgreement reproduce the diagnostic without the sign check. The exact current and earlier source digests, exclusions, fitted lag and vetoes are in receipt.json. The different physical units of EC and salinity stay separate.

Read natively matched times and half-hour matches separately. A full period has days represented across the run, with sparser public forecasts at later leads. It does not imply continuous coverage for 336 hours. Latest and all-issue checks have different support. Adjacent forecasts share the same observations.
