# Testing pre-origin cycling with explicit station operators

[Sturgeon lab notebook](https://tripofisch.com/sturgeon/lab-notebook/salinity-operator-cycling.html) · Delta salinity · 2026-12-04 · completed

Three pre-origin analyses improve September and early October against once initialization, but worsen late October, November 2 and the storm. More frequent updates are not a general fix.

## Question

Does three-day pre-origin cycling improve persistence once output and innovation operators are explicit, at the existing 10 km covariance?

## Method

Use the same six exposed historical windows and eight excluded targets.

Keep the existing 10 km covariance fixed; compare three daily pre-origin analyses at origin minus 48 hours, origin minus 24 hours and origin with once-at-origin initialization.

Run both legacy and endpoint-cell innovation operators, evaluate both output operators, and retain all harms. Rebuild water/free-origin state exactly and rerun the once-legacy control.

## Measured

Exact baseline parity, source/state hashes and analysis EC-volume increments.

Shared-support daily, quarter-hour, regional, lead-time and tidal errors, with all gains and harms.

## Results

Daily MAE once → three analyses, µS/cm: Sep 03 468.735→455.264; Sep 18 577.084→555.933; Oct 03 626.952→614.781; Oct 18 581.549→593.837; Nov 02 514.468→543.782; storm 538.757→547.715.

Twenty-seven station-event MAEs improve and twenty-one worsen relative to once. November 2 harms include Collinsville +150.4, Emmaton +54.9 and Antioch +100.5 µS/cm. All station and daily harms remain archived.

Storm days 8–14 MAE rises from 488.643 with once initialization to 497.558 with cycling; free is 453.270. Changing the endpoint innovation operator does not remove the qualitative regression.

The three September 3 analysis increments sum to −655.784 billion EC·m³, whereas net inventory at origin differs from free by −666.356 billion after physical exchange. November 2 gives +312.312 and +227.748 billion respectively. These are accounting quantities, not physical kilograms of salt.

On common causal-baseline support, all three simple controls beat cycling in the first four cases. Cycling loses the once-initialized November advantage over the 25-hour mean and prior-day repeat, and narrowly loses to prior-day repeat in the storm.

The independent NumPy audit passes 109,498 checks,1,104 station-branch-panel rows and 15,410 accepted daily branch rows. Maximum normalized inventory residual across the retained controls and cycling branches is 1.6434e-9.

## Physics

Cycling preserves the same hydraulic arrays and reproduces the free-origin digest and once-control traces exactly. Analysis inventory additions and net origin inventory differences are separately accounted because physical exchanges occur between updates. No direct flooded-basin analysis is applied.

## Prediction

Cycling improves three of six aggregate daily MAEs and worsens three against once initialization. It also worsens the storm week-two error. The simple-baseline comparison remains unfavorable in several cases; this does not establish operational 14-day skill.

## Decision

Do not promote cycling automatically. Keep the existing 10 km setting as the declared control; investigate why western stations and the storm respond badly before changing update frequency or selecting regional settings.

## Limitations

Six fixed-calendar nonoverlapping 14-day windows; reused or previously exposed historical conditional comparisons, not independent untouched validation or as-issued forecast skill.

Only existing exact endpoint stations switch to the adjacent channel cell; interior points keep original interpolation. This is an explicitly different output operator, not proof a moving QUAL parcel or physical instrument measures the cell mean. Junction and channel-cell semantics are separate. No station moved.

No direct basin update; basin concentrations change through physical exchange. Preserve and report this limitation.

## Reproduction

Cycling f3 overlay SHA 2d5a1a827b8b1cb4b7f6d0f8d3dde83f61ae935ef14a3a95add70a8ddad0b727 on the frozen f2 source; declaration 880ef7c015bb5eeff1c344146f67197f08369fedac566bf8190c36759b031aed.

Six bounded 1 CPU/1.5 GiB jobs, zero swap, 984.373 event CPU seconds, maximum reported peak 1.1 GiB. Root owns worker restoration and GEFS remains unchanged.

Run cycle.py against the frozen factorial evidence, followed by cycle_score.py and independent audit.py. The evidence archive includes the reused controls, new trajectories, exact support and all analysis increments.

## Record history

- 2026-12-04 · Cycling extension declared before examining the first factorial scores; existing 10 km covariance retained without selection.
- 2026-12-04 · Completed all six declared cycling cases with exact once-control parity; retained the three aggregate regressions and every local harm.
- 2026-12-05 · Reviewed explicit physics, prediction and decision badges during the publication audit. Removed automatic keyword inference, which could mistake negated gains or retention of a control for candidate success. Original measurements, result prose and evidence are unchanged.

[Evidence and original files](https://tripofisch.com/sturgeon/lab-notebook/salinity-operator-cycling.html#evidence) · [Record](https://tripofisch.com/sturgeon/lab-notebook/records/salinity-operator-cycling.json)
