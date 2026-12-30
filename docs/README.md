# Sturgeon documentation

Use the [architecture](../ARCHITECTURE.md) to trace a request or decide where a change belongs. The [catalogue](catalogue.md) links to every Markdown guide, release note and archived study in this checkout.

## Choose a starting point

| I need to… | Read these |
| --- | --- |
| Understand what is live | [Current defaults and limits](current-model.md), [2.1.6 release](release-2.1.6.md), [2.1.5 release](release-2.1.5.md), [2.1.4 release](release-2.1.4.md), [2.1.3 release](release-2.1.3.md), [2.1.2 release](release-2.1.2.md), [2.1.1 release](release-2.1.1.md), [2.1.0 field checkpoint](release-2.1.0.md), [next work](release-next.md) |
| Trace a forecast | [Data flow and cycle diagrams](how-it-works.md), [regional inputs, reaches and schedules](regions/README.md), [published files](format.md) |
| Develop or review code | [Local build and checks](../README.md#local-quickstart), [module rules](../seams.toml), [maintenance findings and timings](quality/code-review-2.1.md), [original specification](specification.md) |
| Work on the map | [Browser build and tests](../ui/README.md), [basemap](basemap.md), [channel paths](channel-paths.md) |
| Check scientific assumptions | [Maths](maths.md), [parameters](parameters.md), [block contract](contract.md), [references](references.md), [2.1.0 field results](../tools/validation/scorecard_20261225/eighteenth/README.md) |
| Operate the service | [Runner installation, updates and locks](../runner/README.md), [DSM2](../runner/dsm2/README.md), [viewer server](../runner/web/Caddyfile), [website edge](https://github.com/TripoFisch/tripofischwebpage/blob/main/deploy/web-edge.Caddyfile) |
| Reproduce an experiment | [Tools and requirements](../tools/README.md), [compute jobs](../runner/compute/README.md), [weather collection](../runner/compute/GEFS.md), [lab notebook procedure](lab-notebook/README.md) |

The [regional guide](regions/README.md) is generated from the actual configuration. The additional [Columbia](regions/columbia.md), [New York](regions/ny-harbor.md), [Puget Sound](regions/puget-sound.md) and [Venice](regions/venice-lagoon.md) notes describe the design work for those regions. The generated validation pages cover [rivers](validation/validation-rivers.md), [Bay–Delta](validation/sf-bay-delta.md), [Rhine–Meuse](validation/rhine-meuse.md) and [Columbia](validation/columbia.md). Use the release field results for the wider comparison.

## Keep the guides in sync

Run from the repository root. A Git checkout and Python 3.11 or newer suffice for the index. The full validation workflow uses Linux, the [Python test dependencies](../python/pyproject.toml), native bindings, Rust and Node. The [CI workflow](../.github/workflows/ci.yml) lists the exact commands and additional reproducibility jobs.

| Changed input | Check |
| --- | --- |
| Documents, schedules, reaches | `python -I tools/docs_index.py --check` |
| Dependencies or module boundaries | `python -I tools/check_seams.py` |
| References, equations, parameters | `python -I tools/references.py --check`, `python tools/maths_doc.py --check`, `python tools/params_doc.py --check` |
| Model blocks or substance properties | `python -I tools/check_contract.py --check`, `python -I tools/substances.py --check` |
| Validation catalogue or generated checks | `python -I tools/review_data.py --check`, `python tools/validation_doc.py --check` |
| Diagrams or experiment records | `python -I tools/data_flow.py --check`, `python -I tools/lab_notebook.py --check`, `node --test tools/notebook_assets/test_notebook.mjs` |

After adding or moving a page or changing the schedule, run `python -I tools/docs_index.py` and inspect both generated guides. The link check covers local inline Markdown links and images, including exact filename case. External services, heading anchors and the scientific content of historical reports need separate review. Keep the original paths in archived reference snapshots. The checker resolves them relative to the captured source path.

## Research without a separate README

These older experiment directories use a plan or executable entry point. Preserve the original inputs and evidence when comparing a new run.

- [Observed salinity boundaries](../tools/validation/salinity_boundary_observations/plan.json) lists inputs for the [collector](../tools/validation/salinity_boundary_observations/fetch.py).
- [Second 1.9.0 study group](../tools/validation/v190_dev_batch2_elucidation_20261211/check_v19_batch2_60experiments.py) checks the series of experiments, including regional additions.
- [1.9.1 field replays](../tools/validation/v191_targeted_scorer_and_field_followups_20261211/run_c147_v191_honest_field_bakeoff_and_replays.py) address scoring and held-out comparisons.
- [1.9.2 display checks](../tools/validation/v192_ui_plume_shear_and_water_completeness_20261211/run_c148_v192_shear_plume_basemaps_and_6region_completeness.py) cover shear, plume display and six-region coverage.
- [2.0 physics experiments](../tools/validation/v200_physics_promotions_and_9region_bakeoff_20261218/run_c149_v200_physics_barrier_ontogeny_and_classic_streams.py) precede the [nine-region comparison](../tools/validation/v200_physics_promotions_and_9region_bakeoff_20261218/run_c150_v200_grand_9region_14day_bakeoff_and_severe_events.py).

Dated documents record what was true during a release or experiment. Consult [current defaults](current-model.md) and the [regional files](regions/README.md) before applying a historical setting to a new run.
