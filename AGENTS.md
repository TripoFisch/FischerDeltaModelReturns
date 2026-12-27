# Working on Sturgeon

Every change needs an experiment in the [lab notebook](docs/lab-notebook/README.md). Group routine implementation and regression checks with the question they test. Give a new question or separately chosen follow-up its own page.

1. Before inspecting new results, create a dated running record in `docs/lab-notebook/entries/`. Link the frozen question, control, candidates, scope, selection and stop rules, observations, issue-time cutoff, held-out periods and input receipts. Record what can actually be reproduced.
2. Match competing models at the same site, quantity, issue, target and measured time. Separate actual forecasts from replays, held readings and diagnostic runs. Report missing support, adverse changes and uncertainty alongside gains.
3. Append the results, dated evidence and decision. Keep failed and inconclusive experiments visible. Make a model decision only from an experiment. Separate physical support, predictive skill, the decision, and whether it reached production. A retrospective reconstruction must say what is missing and when it was written.
4. Rebuild the notebook with `python -I tools/lab_notebook.py`. Verify with `python -I tools/lab_notebook.py --check` and the notebook tests. Include the evidence, rendered pages and records. Refresh generated references and the documentation catalogue when their sources change.
5. Keep the public scorecards focused on measurements, fair comparisons, verified forecast reach and present limitations. History belongs in [release notes](docs/release-next.md). Decisions belong in the notebook. Preserve issued data, tagged releases, and protected holdouts. Retain the previous runner deployment only until the replacement passes live verification.
