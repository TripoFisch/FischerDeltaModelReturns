# Salinity verification update: observation vintages and support

This package explains ranking changes across the retained 03 UTC, 04 UTC and actual scheduled 05 UTC observation captures. The forecasts, both pre-origin baseline captures, station operators, scoring implementation and observation QA are unchanged. The read-only diagnostics perform no observation retrieval, model run, refit, service change or same-hour alternative capture.

## Actual installation and receipt chronology

The finite v2 verifier was installed from merged main **0947a50229c36e3c7305c8599eb53cc81212a7bb** after its source bytes and main ancestry were checked. The deployment receipt records verification at **2026-12-06 04:24:41 UTC**, a successful initial capture, and timer enablement. The earlier package's “proposal only” wording describes its historical state; it is not a claim about the current installation.

The read-only service inspection at **04:35:31 UTC** found the timer active, with its next run scheduled for **05:05 UTC**. The service runs as `fdmr` under `fdmr-research-hour.slice`, CPU quota 1 CPU, MemoryMax 2 GiB, zero swap and one numerical thread. Its source is root-owned mode 0444; its capture directory is `fdmr`-owned mode 0750. `ProtectSystem=strict` restricts writes to the capture directory. The calendar ends December 21 at 07:05 UTC; the verifier refuses requests at or after 08:00 UTC, the forecast end plus 48 hours. No installed settings were changed in this workstream.

| Observation vintage | Actual received UTC | Requested cutoff UTC | Accepted observations | Original / supplemental common pairs |
|---|---|---|---:|---:|
| v1 / 20261206T03 | Dec 6 03:57:09 | Dec 6 03:45 | 7 | 2 / 7 |
| deployed v2 / 20261206T04 | Dec 6 04:24:41 | Dec 6 04:15 | 19 | 4 / 19 |
| scheduled v2 / 20261206T05 | Dec 6 05:05:00 | Dec 6 05:00 | 39 | 6 / 39 |

The installed source SHA-256 is `4859829f91ccbefb2d0c2e589901fa5eac23005e07b38dc451d639fcbbbaa8d9`. The frozen forecast SHA-256 remains `ecc85b3998c408212a811301c0065efac1f691ec21ec98b63bfe0d3b35924e19`; the supplemental baseline SHA-256 remains `f7f406362e4d92b5faf03e3d9ebf6053995707eb5192faa42a8a9c2d10a22af8`. `plan.json` pins both complete-capture receipts and the deployment receipt. Actual installed source and unit text are retained, rather than inferred solely from repository templates.

## Diagnostic method

For each separately named baseline version, intersect the old and new exact common masks; retain all losses and additions. Split additions by whether the station was represented before, crossed with whether the timestamp was already elapsed at the old cutoff. This complete partition uses station/time metadata, not prediction errors.

Recalculate the old intersection under both observation vintages. Separate MAE change into three ordered terms: dropping lost cells, revising accepted observations on the intersection, and adding new cells. These terms add exactly to the reported total change. They are descriptive accounting, not a causal claim of improved physics.

Every normalized value/flag/source-date/QA-decision change is retained. New `-9999` placeholders becoming valid observations are availability changes; they are distinguished from changes to already accepted values. The first v2 capture has a fresh internal revision chain, so this explicit comparison also bridges the old and new output roots. The audit checks that the old and installed `normalize` function ASTs match, and that the two captures have identical plan, methods and QA identities. The code change between roots hardened output identity; it did not change observation QA.

No original observation is revised in this pair. The seven supplemental common pairs are identical in both vintages, and their scores remain identical. Twelve new cells explain the entire aggregate ranking change. See `RESULTS.md` for the full partition and station accounting.

## Reproduce

From the repository root, with NumPy installed:

```sh
python tools/validation/salinity_verification_update/audit.py \
  --frozen tools/validation/salinity_prospective_contest/evidence
python -m pytest --import-mode=importlib tools/validation/salinity_verification_update
python tools/validation/salinity_verification_update/compare.py \
  --frozen tools/validation/salinity_prospective_contest/evidence \
  --out /path/to/NEW-result-directory
```

The comparison refuses an existing output directory, altered capture members, changed frozen arrays, unelapsed receipt support, incompatible QA/plan/method identities, or a source identity different from the deployed capture. It reads every capture from a retained snapshot and makes no provider requests.

The independent audit imports no producer or scoring module. It reconstructs observed vectors from raw provider rows, every partition mask, scalar metric, harm and additive MAE term. It passed **3,379 scalar checks**, **220 panels**, **709 overlapping harm records**, and all **18 capture-member hashes**, with maximum absolute difference **3.64e-12**. Five focused tests cover exact partitioning, support-driven ranking changes, accepted revisions plus losses, QA/source changes, and empty intersections. The previously retained full T04 audit separately passed 32,079 checks; its receipt is included unchanged.

The actual diagnostic ran at **04:38:55 UTC** in a separate compute directory under the research slice with requested limits of one CPU, 1 GiB, zero swap and one numerical thread. Its execution journal and exact analysis-source hash are retained. Prior scientific packages, operational source and capture directories remain untouched.

The original executed comparison and audit source are preserved byte-for-byte in `evidence/executed-source-t03-t04/`. The current command-line interfaces additionally accept `--plan` for a later explicit receipt pair, and the audit accepts `--comparison` for its distinct result. This changes only input-path selection; it does not change numerical or QA rules. The original T03/T04 result and first audit receipt remain unchanged.

## Later scheduled captures and notebook updates

The installed timer remains authoritative. Do not force future clocks, trigger an extra request, replace a successful same-hour capture or infer missing observations. The 05:05 UTC capture was pending when the original T03/T04 comparison ran. It subsequently completed successfully at 05:05:00 UTC through the installed timer, with its actual journal, receipt and raw rows now retained separately. At 05:05:32 inspection, the timer was active and its next run was 06:05 UTC.

The new `plan-t03-t05.json` and `plan-t04-t05.json` pin that completed capture (SHA-256 `43155577f108bce77363649a6ebd4246bcd3f726501fd56677e398f75e0c932c`). They retain the original partition rule and use separately named outputs; no T03/T04 evidence is overwritten. Both earlier fixed supports remain numerically unchanged. T05 has 39 supplemental pairs, including 20 additions since T04: 15 delayed readings and five newly elapsed readings, all at previously represented sites. Its latest accepted target is 04:45 UTC; 1,260 target timestamps remain pending.

The actual capture and scoring ran on compute under the installed limits. Read-only post-capture comparisons and independent audits ran locally at 05:05:57 UTC. The full T05 audit passed **32,103 checks**; T03/T05 and T04/T05 comparison audits passed **3,752** and **3,607** checks, respectively. Both comparison audits cover 220 panels and all 18 source member hashes; maximum metric discrepancy was 7.28e-12. T05 retains 72 original-baseline and 267 supplemental-baseline overlapping harms. No daily mean is eligible.

```sh
python tools/validation/salinity_live_verification/audit.py \
  tools/validation/salinity_verification_update/evidence/inputs/20261206T05 \
  tools/validation/salinity_prospective_contest/evidence
python tools/validation/salinity_verification_update/audit.py \
  --frozen tools/validation/salinity_prospective_contest/evidence \
  --plan tools/validation/salinity_verification_update/plan-t04-t05.json \
  --comparison tools/validation/salinity_verification_update/evidence/results-t04-t05/comparison.json
```

Use the corresponding `t03-t05` paths to audit the fixed original seven observations against the newest vintage. To reproduce either comparison in a fresh directory, pass its explicit `--plan` to `compare.py` with a new `--out` path.

When a later scheduled capture completes, retain its actual raw receipt, source identity and member hashes in a new evidence version. Run the existing full-capture audit, then compare against a named earlier vintage using a new explicit plan and output directory. Keep the original seven-pair comparison visible alongside expanded support; record any accepted-value revisions separately. Update the notebook with receipt time, cutoff, exact station/time support, both baseline versions, all harms, pending targets and the finite service's observed status. Do not overwrite this T03/T04 result or promote a candidate from a changing small sample.

No daily mean is yet eligible. The forecast still ends December 19 at 08:00 UTC, leaving 19 hours unavailable from a full 14-day horizon. Storm classification remains unassigned. The published evidence stays below 8 MB per file; full frozen prediction inputs remain in the immutable prior package, referenced by hash.
