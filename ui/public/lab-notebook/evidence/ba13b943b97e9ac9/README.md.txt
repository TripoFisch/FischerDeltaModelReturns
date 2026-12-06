# Live verification of frozen salinity forecasts

This package retrieves elapsed CDEC observations and scores the existing s5 forecasts. It never runs the physical model, changes the origin state, fits parameters, reinitializes, or revises prediction arrays. The prior `salinity_prospective_contest` package remains immutable.

The forecast was completed at **2026-12-06 02:54:53 UTC**, before its **03:00 UTC** origin. Its 1,268 quarter-hour targets end **December 19 at 08:00 UTC**; the last 19 hours of a full 14-day forecast are unavailable. The eight fixed station operators are OBI, MDM, PPT, PCT, CSE, EMM, ANH and JER. Collinsville is CSE, never a substitute CLL series.

`plan.json` pins the forecast, forecast receipt, supplemental baseline, supplemental receipt and original scoring implementation by SHA-256. Those five hashes are checked before retrieval and again after scoring. The original station operators and pre-origin QA/latency/staleness rules are inherited from those frozen inputs. Observation verification uses a separately named QA version; verification observations do not become model inputs.

## Observation and version contract

* Requests specify the exact elapsed minute interval in CDEC's fixed PST convention (UTC minus eight hours). A retained endpoint probe verified that minute endpoints are honored. A response outside the requested elapsed interval is a hard failure, not silently trimmed.
* The current run retrieves the entire elapsed forecast prefix, with a 45-second request timeout and 7 MB response bound. Each UTC hour has at most three attempts; one invocation makes one request. A kernel lock prevents overlapping writers and releases automatically on process exit. Interrupted attempts remain visible, and a later invocation creates a new attempt.
* Raw bytes, HTTP headers, actual request/completion timestamps, source flags and `obsDate` values are retained. HTTP `Date` is not treated as observation availability. Source revision identifiers are unavailable when the provider supplies no ETag or Last-Modified header; observed content changes are tracked instead.
* QA v1 accepts exact target timestamps with blank flags and finite EC in 0–60,000 µS/cm. Conflicting duplicates are rejected. There is no interpolation, spike-based outcome selection, imputation or refitting. Every normalized row records its decision. Absent stations remain absent.
* Each completed observation vintage is immutable. Repeated calls in the same UTC hour validate the saved manifest and return without another request. New hours retain complete new snapshots and added/changed/withdrawn rows against the previous completed vintage. Older raw data, QA and scores are never overwritten. A root-wide identity guard checks the registry, all completed receipts and interrupted attempt requests before any network work. A changed QA or code version requires a new output root; do not mutate a completed vintage.
* `original_store_capture` uses the baseline arrays embedded in s5. `supplemental_preorigin_primary_s6` uses the separate native CDEC baseline capture completed at 02:58:48 UTC, after model completion but still before the common origin. The three physical branches are identical between comparisons. Each comparison uses one exact mask shared by all six predictors; mask differences between baseline versions are explicit.
* All western/interior/station, lead and daily panels and all positive MAE harms are retained. Daily means require at least 48 common quarter-hours per station-day. Empty panels remain empty, not zero error. Storm status stays unclassified because no prospective storm classification was frozen. A forecast-skill claim needs substantially more observations than the current prefix.

## Reproduce without fetching

From the repository root, with NumPy installed:

```sh
python tools/validation/salinity_live_verification/audit.py \
  tools/validation/salinity_live_verification/evidence/captures/20261206T03 \
  tools/validation/salinity_prospective_contest/evidence
python -m pytest --import-mode=importlib tools/validation/salinity_live_verification
```

The audit reads raw provider rows and independently reconstructs observations, every common-mask cell, all scalar panel metrics and the complete harm lists. It does not import the score implementation. It is read-only unless given `--receipt NEW_PATH`, which refuses overwrite. The first real capture passes **31,815 scalar checks**. Eleven focused tests cover time refusal, QA/duplicates, revisions, idempotence/tamper detection, retry preservation, expiry/frozen hashes, scalar score reconstruction and cross-hour code/QA changes after completed or interrupted attempts.

For an authorized new elapsed capture on compute:

```sh
/home/fdmr/venv/bin/python verify.py \
  --out /srv/fdmr-compute/research/salinity-live-verification-20261206w-v2/captures \
  --frozen-root /srv/fdmr-compute/research/salinity-contest-20261206v \
  --methods /srv/fdmr-compute/research/salinity-contest-20261206v/methods.py
```

Run this inside `fdmr-research-hour.slice` with one numerical thread, CPUQuota=100%, MemoryMax=2G, MemorySwapMax=0 and `/etc/fdmr-research.env`. The current one-shot used those requested limits; the journal records successful completion. Transient-unit properties were garbage-collected after completion, so the package does not misrepresent a later empty property query as a resource measurement.

## Finite service proposal — not installed

The `.service.example` and `.timer.example` files are review material. **No recurring service or timer has been installed or enabled.** Review the scripts, merge to main, and pin `REVIEWED_MAIN_SOURCE` to that merged source before installation. The service needs a fresh `/srv/fdmr-compute/research/salinity-live-verification-20261206w-v2/captures` directory writable by `fdmr`. Create that directory explicitly during deployment; keep the root-owned v1 capture untouched. Keep frozen inputs and source read-only.

The proposal runs hourly at minute 05, December 6–20, then 00:05–07:05 UTC on December 21. Code refuses network requests at or after **December 21 08:00 UTC**, the forecast end plus 48 hours of provider-delay allowance. The final scheduled retrieval is 47 hours 5 minutes after forecast end; later revisions remain outside this experiment. The calendar ends that day; this is a finite compute experiment, not an application reminder. `Persistent=true` allows one bounded catch-up after downtime; expiry still refuses late network work.

One job is limited to 180 seconds and one CPU/2 GiB/zero swap, below this workstream's 2 CPU/6 GiB allocation. It reads public CDEC observations directly and never accesses or modifies runner state. Failure attempts retain diagnostics; three failed attempts in one hour require review. Reviewers can change the deployment schedule before installation without altering the frozen prediction or completed scientific receipts. Any scientific QA change must receive a new named plan/output version.

`package_evidence.py` builds a deterministic compact archive and SHA-256 manifest. Every published member and archive is below 8 MB. The package includes raw observations and execution receipts; the immutable forecast and baseline bytes remain in the prior package and are referenced by exact hashes.

## Version boundary repair

The first capture used the retained source in `evidence/executed-source-v1/`. Its same-hour idempotence check did not reject a changed code/QA identity in a later hour. The current source adds that root-wide pre-network refusal, including interrupted attempts, without changing normalization or scoring arithmetic. Four regression cases cover code and QA changes after both successful and interrupted captures. The first capture and its audit remain byte-for-byte unchanged; it has not been refetched. The scheduled proposal now uses a fresh v2 root. Its first capture starts a separate revision chain; the v1 snapshot remains available for explicit cross-version comparison. No v2 service, timer or capture has been installed or run.
