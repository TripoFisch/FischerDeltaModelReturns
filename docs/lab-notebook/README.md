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

**Release policy from 2026-12-04:** publish through the official website release
workflow. The website agent owns rollout while that workflow is being repaired.
Push reviewed source and generated pages for inclusion in that release; do not
run a separate direct deployment or edit live symlinks/Caddy as an alternative.
The last direct notebook release was commit `90b67c0`, with 27 records. Later
navigation and research changes require the official release path.

Verify the public route, experiment pages and evidence hashes after the official
release. Preserve existing map controls. Research outcomes being committed does
not authorize promoting their candidate model settings.

The retained helper runner/web/deploy_notebook.py records the earlier mechanism
and can be integrated into the official workflow: its app
step clones the currently live viewer assets, adds the reviewed notebook archive,
verifies record/evidence hashes and swaps the app symlink atomically. Its edge
step verifies and copies the same manifest to a separately retained static release
on the web edge, installs /sturgeon/lab-notebook/ and a landing-page link, validates
Caddy and verifies responses, with backups and rollback on error.
It does not install Python/Rust model code or restart model cycles. Later ordinary
viewer builds can include a notebook mirror; the canonical web notebook remains
available independently of model/viewer updates. The official workflow must
publish the reviewed artifact consistently to the canonical route and any mirror
it maintains, using the recorded artifact and manifest hashes.

The helper's edge step has a `--content-only` option: it checks
the existing route, swaps only the notebook release and verifies its manifest,
without editing the website landing page or Caddy configuration. This capability
does not authorize invoking the helper outside the official release workflow.

Full TripoFisch website releases must retain the notebook route and landing-page
link. The website agent is synchronizing the live website into its own repository;
coordinate through the reviewed source handoff rather than replacing its layout.
