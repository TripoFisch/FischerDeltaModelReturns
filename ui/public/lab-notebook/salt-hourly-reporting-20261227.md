# Does an hourly gauge lose its place when a neighbour reports every 15 minutes?

[Sturgeon lab notebook](https://tripofisch.com/sturgeon/lab-notebook/salt-hourly-reporting-20261227.html) · Delta salinity · 2026-12-27 · completed

Keeping hourly gauges nearly restored the full trajectory in every trial, but reduced average daily error against measurements in only one period.

## Question

Can measuring coverage in hours protect useful salt information when only some gauges report hourly?

## Method

On the same three origins thin every other given station in the declared, original order to readings at the UTC hour. Keep even indices starting at zero on their original clock and thin odd indices. Keep all other data and the eight evaluation gauges unmodified. This approximates a mixed reporting schedule, without changing actual measurement values. Compare the network-wide minimum and the independent hour rule on these identical reduced inputs. Compare both with the full unthinned analysis.

## Measured

Assess acceptance counts, station and event daily absolute and relative errors, RMS at measurement time and mean departure from the original full observation run. To justify further work require more accepted paired gauges, a smaller absolute departure from the full result and lower daily absolute error against measurements in at least two events. Report any individual harms over 5 percent. Timing of artificial downsampling is fixed before testing. This cannot justify operational adoption by itself.

## Results

Keeping hourly gauges nearly restored the full trajectory in every trial, but reduced average daily error against measurements in only one period.

With alternate stations reporting hourly, the original method kept 18 input gauges each time. The independent clock kept 34, 33 and 34. Compared with the full model, mean absolute departures fell from 20.60 to 0.19, 42.08 to 0.14 and 19.48 to 0.04 µS/cm.

Against observations the daily errors changed from 589.16 to 576.99, 568.57 to 581.56 and 533.61 to 538.76. The October cost was highest at Collinsville, Antioch and Jersey Point. Antioch and Jersey Point lost again in November. Prisoners Point lost in September.

## Physics

Reporting every hour can cover the whole tidal day. Restoring all inputs also restores their errors.

## Prediction

The independent hour check failed the two-event improvement requirement despite restoring information.

## Decision

Reject a change to routine forecasts based on this test. Investigate the influence of individual input regions.

## Limitations

These are reused historical periods with some later boundary information. The forecast comparisons pair each model and hold on the same clocks. The available evidence does not establish skill against an independent DSM2 forecast with this update.

The reporting pattern was deliberately thinned and is not a record of actual outages.

## Reproduction

Use the attached field report for commands, revision, data requirements and cutoffs. Check the archived summaries offline. Full extraction requires the original files. Use the preserved historical snapshots for exact comparisons.

## Record history

- 2026-12-27 · Registered on December 27 before testing this question.
- 2026-12-27 · Results checked on 27 December UTC. Reject a change to routine forecasts based on this test. Investigate the influence of individual input regions.

[Evidence and original files](https://tripofisch.com/sturgeon/lab-notebook/salt-hourly-reporting-20261227.html#evidence) · [Record](https://tripofisch.com/sturgeon/lab-notebook/records/salt-hourly-reporting-20261227.json)
