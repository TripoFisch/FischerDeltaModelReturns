# Sturgeon lab notebook

The canonical experiment records live in entries/*.json. Their complete readable
pages are published at https://tripofisch.com/sturgeon/lab-notebook/. Reading the
question, method, measurements, result, decision and supporting evidence must not
require GitHub, a checkout, an account or JavaScript.

Run `python tools/lab_notebook.py` after editing a record. Generated pages and
copied evidence live in ui/public/lab-notebook and travel with ordinary viewer
builds. CI runs `python tools/lab_notebook.py --check` to detect stale pages,
missing evidence and invalid records. Public evidence is copied byte for byte;
manifest.json records its SHA-256 hashes. Large native archives stay on compute;
publish compact receipts and state that access limitation.

## Replaying earlier results

When a cited source file changes, preserve the tested bytes under
`docs/lab-notebook/snapshots/<entry-id>/<original-path>` before regenerating.
The manifest records the actual source path and checksum. A later checkout
may have a different live copy of that module. Use the experiment's recorded
revision or restore the listed snapshots at their original paths **in a
separate scratch copy**. Include related entries when two experiments used
the same receipt. Verify the stored checksum before running the instructions.

For example, the missing-interval and changing-field checks share a receipt.
Use revision `e5bba70e6` for their exact source checks. To check movement on
a newer engine, capture the focused Rust output on that engine and pass the
resulting log to the earlier verifier in the scratch copy. The verifier checks
the original source hashes as well as the numerical results.

## Experiment first

Record every study, including operational and reporting checks. Put routine
tests on the page for the question they support. Write a running record
before inspecting results. No model change is selected without an experiment.
Log the decision even when a candidate fails or data never arrive. Retrospective
pages disclose their reconstruction date and cannot establish prior registration.
See [the working rules](../../AGENTS.md) and [the reconstruction audit](../quality/experiment-audit-20261227.md).

## One page per scientific experiment

Group its fixed controls, variants and sensitivity cases on one page. Give a
new question or separately declared follow-up its own stable dated ID. A software
test is not automatically an experiment. Keep unsuccessful and inconclusive
results, failed support gates, and abandoned candidates visible.

Every record needs id, title, date, phase, status, summary, question, physics,
prediction and decision strings; method, measured, results, limitations and
reproduction paragraph arrays; evidence entries with label and repository-relative
path; and dated history entries with date and note. Status is running, completed
or blocked. source_commit is optional, and must be the full actually tested
commit, never the later documentation commit. Do not invent missing provenance.

Every record also requires explicit `physics_verdict`, `prediction_verdict` and
`decision_verdict`. Badges are never guessed from words in the prose:

| Field | Accepted values |
| --- | --- |
| `physics_verdict` | `supported` (a checked mechanism), `limited`, `diagnostic`, `withheld`, `rejected` |
| `prediction_verdict` | `not-evaluated`, `no-gain`, `mixed`, `regression` |
| `decision_verdict` | `retain` (repair), `research`, `reject` (do not promote), `followup` |

“Not evaluated” is different from an evaluated comparison showing no gain.
Retaining a control does not make a rejected candidate a retained repair.
The December 2026 migration adds a dated review note to each existing record;
it preserves the original results and evidence. New vocabulary needs a reviewed
schema change in `tools/lab_notebook.py`, not an unrecognized string.
Notebook presentation sources are in `tools/notebook_assets/`; the builder owns
record validation, escaping, evidence hashing and page assembly.

Start the page before a new experiment's results are examined. Record the frozen
plan, hypothesis, controls, selection rules, metrics, model/data versions,
availability cutoff and hash receipts. Distinguish forecast/reconstruction/oracle,
calibration/reused/independent events, and numerical tests from field validation.

On completion, report absolute errors, units, support masks, baseline comparisons,
harms and failed gates alongside improvements. State the physical and predictive
verdicts separately, and distinguish a decision to retain a candidate from actual
production deployment. List reproducible commands or link the served detailed
instructions. Record unavailable raw data honestly.

Append dated corrections with their reason; never silently rewrite a failed
experiment into a success. Git retains the complete revisions, and each published
record carries its hash and readable history. Backfilled entries explicitly say
retrospective write-up. coverage.json lists remaining gaps; the initial catalogue
does not claim every historical run has already been migrated.

## Publication

The notebook is static HTML. Its own pages and evidence require no model runner
or database query. The Sturgeon landing page links to /sturgeon/lab-notebook/;
viewer builds also include /sturgeon/bay-delta/lab-notebook/.

**Release policy from 2026-12-04:** merge reviewed source and generated pages
into `main` before deployment. The Sturgeon deployment owner uses
`runner/update.sh` for CT 705 (model, engine and viewer) and
`runner/web/deploy_notebook.py edge --content-only --source-commit FULL_SHA`
for CT 703's canonical notebook. These are the official Sturgeon entry points;
they verify the source commit belongs to `main`. The separate
`tripofischwebpage/scripts/deploy.py` deploys the static website, not Sturgeon.
Do not replace either workflow with manual live-file or symlink edits.

Verify the public route, experiment pages and evidence hashes after the official
release. Preserve existing map controls. Research outcomes being committed does
not authorize promoting their candidate model settings.

The helper runner/web/deploy_notebook.py supports the canonical edge publication.
Its former notebook-only `app` role is disabled: the viewer and its notebook
mirror must be rebuilt together by `runner/update.sh`, preserving one verified
source and artifact manifest. The edge step verifies and copies that notebook
to a separately retained static release with response checks and rollback on
error. It does not install Python/Rust model code or restart model cycles.
The canonical web notebook remains available independently of model/viewer
updates. Publish the same reviewed artifact to both routes using its recorded
manifest and file hashes.

The helper's edge step has a `--content-only` option: it checks
the existing route, swaps only the notebook release and verifies its manifest,
without editing the website landing page or Caddy configuration. This capability
does not authorize invoking the helper outside the official release workflow.

Full TripoFisch website releases must retain the notebook route and landing-page
link. The website agent is synchronizing the live website into its own repository;
coordinate through the reviewed source handoff rather than replacing its layout.
