# Scheduled salinity verification arrivals

This package scores the already-issued 03:00 UTC December 6 forecast against later observations. It keeps the three physical branches and both pre-origin baseline versions unchanged. There is no physical rerun, initialization, fitting, tuning, new provider request or change to the installed timer.

The protocol was frozen at 08:21:13 UTC before inspecting new scores. Include every completed scheduled observation vintage T06 through T11, compare each against fixed T05 and its preceding completed scheduled vintage, and retain missing hours explicitly. T12 and later are outside this round. The initial T06–T08 batch is complete; T09–T11 are pending. Later batches append new snapshots, plans, results and manifests without changing earlier evidence.

The finite ingestion service runs on **bay-model compute**, pinned to merged main `0947a50229c36e3c7305c8599eb53cc81212a7bb`. It uses one CPU, 2 GiB and zero swap under `fdmr-research-hour.slice`. Manual read-only audits use a separate directory with one CPU, 2 GiB, zero swap, one numerical thread and a 30-minute wall limit. These audits do not invoke or modify the operational service.

`snapshot.py` copies only named completed captures and the exact installed experiment sources. It checks regular nonsymlink files under the specified experiment root, a fixed filename whitelist, byte limits, completion manifests and identical source hashes between inventory and export. Every batch preserves its actual snapshot time. Provider receipt time, raw rows, flags, source dates, normalized QA decisions, revised/withdrawn observations and missing support remain in the original captures. Observation QA is `cdec_exact_blank_flag_range_v1`: exact quarter-hour targets, blank flags, finite EC from 0 through 60,000 µS/cm, conflicting duplicates rejected, no interpolation or imputation.

`compare.py`, `audit.py` and `full_audit.py` are byte-identical copies of the previously reviewed comparison and independent scalar audit implementations. `run_batch.py` adds orchestration and before/after input/source hash checks only. Every pair plan pins both complete captures and the installed source, deployment receipt, frozen predictions and baseline arrays.

Each baseline version has one exact mask shared by all six predictors. The comparison separates fixed intersection, losses and additions. Additions are partitioned by previously represented/new stations and already/newly elapsed timestamps. The ordered MAE decomposition reports support loss, observation revision on the fixed intersection and support expansion; it is descriptive and does not establish a model improvement. The original and supplemental baseline cohorts must never be pooled. Every station, western/interior group, lead panel, daily-mean eligibility test and positive MAE harm is retained. Storm status remains unclassified because no prospective storm rule was frozen.

From the repository root, replay the retained independent audits without network or writes:

```sh
python tools/validation/salinity_verification_arrivals/reproduce.py
```

To reproduce a batch's comparisons in a new output directory:

```sh
python tools/validation/salinity_verification_arrivals/run_batch.py \
  --root tools/validation/salinity_verification_arrivals \
  --frozen tools/validation/salinity_prospective_contest/evidence \
  --freeze tools/validation/salinity_verification_arrivals/freezes/batch-t06-t08.json \
  --out /path/to/NEW-output-directory
```

The frozen forecast was completed before origin and ends December 19 at 08:00 UTC. Its final 19 hours of a full 14-day horizon are unavailable. This round covers only the first few hours; daily and later-lead support remain unavailable. An expanding cumulative observation cohort is not a new forecast, a controlled improvement, or evidence of general forecast skill.
