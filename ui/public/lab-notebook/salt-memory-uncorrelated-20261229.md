# Does a history of skill at one station explain a disagreement across several measurements of the same water?

[Sturgeon lab notebook](https://tripofisch.com/sturgeon/lab-notebook/salt-memory-uncorrelated-20261229.html) · Bay-Delta water pathways · 2026-12-29 · completed

Agreement with a pair of other instruments did not reliably identify a persistent local offset.

## Question

Nearby instruments can disagree temporarily on the salinity of a moving front. Local support is less credible if timing and mean both differ inconsistently over two recent days.

## Method

Use all earlier gauges to form a robust cross-station displacement signal with and without the target. Use only stations whose earlier measured patterns are synchronized on a training subset. Test using the second portion as a temporal holdout before the issue. Use zero adjustment if fewer than two independent partners. Contrast a shared normalized change with a local offset. Freeze full lists of support and calculate a negative control by reversing the inferred signal.

## Measured

Use each of the original six dated launches plus September 18, with the first observed result used only after sealing every raw prediction for that launch. Do not let a later initialization train an earlier issue. Require at least 24 valid target readings per scored band and the previous support rule of 126 occupied hours in seven days and a recent reading before any adjustment. Preserve the physical model elsewhere. Measure magnitude, excluded stations, paired hold, deletion of each entire station or start and DSM2 QUAL at five and seven sites on the matching three launches. Keep first five days, week two and day 14 separate. Retain the original seven-window 5 percent station stress gate. Show unmodified control results on identical samples. No direct promotion on known data.

## Results

Of 301 station starts, 272 had recent history and 89 had at least two screened partners across seven dates.

The leave-target-out rule gave 436.99 µS/cm, inclusion 432.04 and the capped rule 436.68, against 431.04 for the impulse and 433.93 for the release on the six dates.

Reversing the shared adjustment gave 459.41. Eleven full-period records deteriorated more than 5% under the first rule and thirteen under inclusion.

## Physics

Correlation across consecutive blocks can reflect a common tide or common forcing. Partner gauges are distinct records without demonstrated physical independence.

## Prediction

The September check improved from 493.88 to 462.90 under the first rule but its largest increase was 14.5%.

## Decision

Reject cross-gauge replacement. Require a water pathway or independent timing evidence.

## Limitations

Repeated development replays with historical forcing. DSM2 QUAL covers only three shared dates. Five better aligned locations and a wider set of seven are shown separately. The two additional marsh gauges carry no direct DSM2 result here. Public forecast skill remains untested.

Development test for an optional meter estimate, separate from transport. Seven earlier dates and comparisons have been examined already. The purely historical instrument forecasts use only prior readings. A prediction with a hydraulic input has later boundary information and is conditional. Reporting delay, seasonal dependence and shared sensors prevent interpreting the total as independent samples. No unmonitored location acquires skill from a successful meter.

## Reproduction

Use the study guide and pinned inputs. Preserve the case clocks, station exclusions and earlier controls. Recreate intermediate arrays in separate private scratch.

## Record history

- 2026-12-29 · Registered the method and acceptance tests before looking at its results.
- 2026-12-29 · Recorded the results and the decision. No deployed settings changed.

[Evidence and original files](https://tripofisch.com/sturgeon/lab-notebook/salt-memory-uncorrelated-20261229.html#evidence) · [Record](https://tripofisch.com/sturgeon/lab-notebook/records/salt-memory-uncorrelated-20261229.json)
