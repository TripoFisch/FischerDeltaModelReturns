# Are improved turn counts a property of a few large rivers?

[Sturgeon lab notebook](https://tripofisch.com/sturgeon/lab-notebook/river-mouth-eventsouth-20261229.html) · Bay-Delta water pathways · 2026-12-29 · completed

A single tributary accounted for 210 of 352 missed reversals among the additional gauges.

## Question

A low-discharge tributary may have many weak sign changes. Raw averages can hide these losses.

## Method

On the seven additional sites compare same-direction events in the same continuous segment, ordered within 90 minutes. Preserve native gauge direction and separate missing or spurious negative-flow hours. Show every station. Look for harm under the frequency-blind smoothing trials. Do not replace observed small reversals by zeros.

## Measured

Keep the four development gauges separate. Test the other seven registered USGS locations using case timestamps, seven prior days of simulated water and the same 2026 analog archive. No changes in sign, no dropping distant stations from the main result, no fitting on the scored fortnight. Require at least 80% same readings in each window. Show whole, both weeks and last day, gains relative to raw water, 72-hour model and holding, counts of missed and false turns, behavior under outages, ±3% and ±15 minutes. Aim for lower mean and median error without any >5% single-site weekly or whole-window regression or increased event counts. Report physical and point diagnostics separately. Keep the 12 earlier transfer controls distinct.

## Results

Of 2,025 recorded turns the raw solution missed 364 and predicted 81 false turns. The prior correction gave 343 and 77. The new estimate gave 352 and 64. Average absolute lag among matched turns fell from 32.29 to 12.47 minutes relative to raw water.

The new estimate got the direction wrong on 2,755 of 49,111 samples, against 5,035 raw and 2,862 with the earlier correction. Missed negative hours fell from 609.25 raw to 307.50 while false negative-direction hours fell from 649.50 to 381.25.

At Jersey Point it missed none of 323 turns. Dutch Slough had no misses among 312 but two false turns. Grant Line Canal still had 210 misses and 20 false turns among 515 measured reversals. Smoothing with five weights reduced the regional missed count to 348 but raised false turns to 67.

## Physics

Events near slack are especially sensitive to threshold and reporting cadence. A match at the right time does not guarantee that the right volume passed.

## Prediction

The regional reduction versus raw water hides a concentration of failures at Grant Line. Nine more turns were missed than with the prior local estimate.

## Decision

Audit brief sign changes and the corresponding volume on the original archive. Preserve all recorded turns as the primary evaluation.

## Limitations

A transfer site was excluded from the first four-site hydraulic readout study. Some of its records appeared in earlier station-only work. Results are means of paired site-start RMSE in m³/s. The recorded discharge sign is unchanged. A gain at a point does not move water in the model. No equivalent issued DSM2 hydrograph was used.

The transfer concerns hydraulic readout stability at other sites. Incoming observations from these stations were already used for station-only experiments. Original water, geometry and clocks were generated with historical inputs. There is no claim of a held-out issue date, external forecast comparison, or production activation.

## Reproduction

Use the study guide and pinned inputs. Preserve the case clocks, station exclusions and earlier controls. Recreate intermediate arrays in separate private scratch.

## Record history

- 2026-12-29 · Registered the method and acceptance tests before looking at its results.
- 2026-12-29 · Recorded the results and the decision. No deployed settings changed.

[Evidence and original files](https://tripofisch.com/sturgeon/lab-notebook/river-mouth-eventsouth-20261229.html#evidence) · [Record](https://tripofisch.com/sturgeon/lab-notebook/records/river-mouth-eventsouth-20261229.json)
