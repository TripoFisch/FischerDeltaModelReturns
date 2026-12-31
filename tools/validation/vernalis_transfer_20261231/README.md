# Reproduce the Vernalis transfer

Keep the same private archive and Python imports as feather_transit_20261231. Add tools/validation/vernalis_transfer_20261231 at the front of PYTHONPATH. The channel survey and observation store must be the preserved development copy. Do not mix revised telemetry into the old launch. The builder requires all four stations and the original paired archive digests.

```sh
study=tools/validation/vernalis_transfer_20261231
python "$study/test_arms.py"
python "$study/generate.py" "$work/agency2/paired.jsonl" "$store/cnrfc-issues" \
    "$work/response/family.jsonl" "$store/ledger/sf-bay-delta.sqlite" \
    "$store/fdmr.sqlite" "$private/vernalis"
python "$study/assess.py" "$private/vernalis" "$store/fdmr.sqlite" \
    tools/validation/feather_transit_20261231/starts.csv
```

Confluence treats tributary inputs as if they were measured where they joined the San Joaquin. Measured adds the mapped distance from each tributary gauge to the confluence. Both still use estimated velocities. The two omit-one controls leave incoming history in place and remove only subsequent guidance at Modesto (11290000) or Ripon (11303000). Crows Landing (11274550) supplies the main channel. Neither raw route uses future Vernalis flows. The station updates use only its earlier available readings. The private geometry file contains visits through 2025 and was refreshed later.

Read times and first-day support in summary.csv and starts.csv. All errors are in m³/s against USGS station 11303500. Leverage is a leave-one-start-out diagnostic against persistence at each gauge. Negative squared error difference favors the branch update. See failures.json for the predeclared gates. No public or provider prediction is scored in this experiment.
