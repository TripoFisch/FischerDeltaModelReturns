# What happens on the previously studied flood season?

[Sturgeon lab notebook](https://tripofisch.com/sturgeon/lab-notebook/hope216-moderate-flood-20261230.html) · Bay-Delta water pathways · 2026-12-30 · completed

On the already explored 2023 dates the conditional shoreline improved across the whole window. No clear image sampled the broad flood needed for the planned test.

## Question

Does the frozen shoreline hold up under a flood much larger than an ordinary winter, using a different gauge record?

## Method

Reuse only the approved earlier Woodland images and federal instantaneous brackets from the margin study for 2023. Fit none of them. Use the pre-2020 fixed-clock training and the unchanged forward method. Score the primary, simpler candidate and six alternatives on the same pixels as one another.

Compare 2023 alone, dates above 500 cubic metres per second, dates from 50 through 500 and low flows separately. Keep a 0.12 m stage shift in either direction. On common clear points where the QA and independent reflectance classifications agree, repeat after excluding the cloud fringe. This additional view is stricter about measurement quality but cannot provide an independent sensor.

## Measured

Require fewer mistakes than connected stage, 300 m switch and static mapped water on each optical test after deleting the single largest gain, no worsening on broad floods and at least two moderate and two broad scenes before recommending this transfer. Include both false wet and false dry counts.

Check whether any gains are robust to fitted regularization by comparing the zero-penalty contact map with the primary half-unit map. Freeze their definitions unchanged.

## Results

Twelve supported images gave 17,068 primary errors for terrain, 15,434 for static water, 11,256 for the older switch and 9,566 for the contact estimator.

Three moderate dates had 2,199 primary errors versus 2,349 for the switch. No image exceeded 500 cubic metres per second. On nine ordinary dates static water still won by 318 pixels.

On high-confidence common labels, 8,300 disagreements remained against 9,838 for the switch. Both contact methods tied on that comparison.

## Physics

The change can help in moderate conditions without representing low flows correctly. A flood season can lack a usable view of the flood itself.

## Prediction

The study uses observed conditions or field sections to test a mechanism. It does not measure an issued forecast or performance against a competitor.

## Decision

Keep the 2023 stress result separate. Seek an independent high-water overpass rather than reclassifying these dates as a new test.

## Limitations

The 2023 scenes were already under study when the method was devised. These results are descriptive stress tests only. They cannot stand in for independent moderate-flow observations.

These previously viewed cases use federal gauge brackets. Their context was already known when the candidates were devised.

## Reproduction

Use the Woodland archive and earlier Woodland inputs described in the field guide. Keep raw observations outside the source tree. Pin the input versions and use the listed Python environment.

From the repository root run python -B tools/validation/hope216_moderate_20261230/verify216.py STUDY_CACHE EARLIER_ROOT MODERATE_CACHE with network access disabled. The verifier replays the unchanged controls and checks all study results.

## Record history

- 2026-12-30 · Registered 2026-12-30T16:44:19.292329+00:00 before examining new evidence.
- 2026-12-30 · Completed 2026-12-30T16:57:25.398833+00:00. The common offline replay verified the source and results against preserved inputs. No operational change.

[Evidence and original files](https://tripofisch.com/sturgeon/lab-notebook/hope216-moderate-flood-20261230.html#evidence) · [Record](https://tripofisch.com/sturgeon/lab-notebook/records/hope216-moderate-flood-20261230.json)
