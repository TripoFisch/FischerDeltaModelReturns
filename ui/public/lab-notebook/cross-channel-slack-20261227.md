# Does a last low flow falsely close the gate during slack tide?

[Sturgeon lab notebook](https://tripofisch.com/sturgeon/lab-notebook/cross-channel-slack-20261227.html) · River budgets and transport · 2026-12-27 · completed

Remembering recent strong flow reduced missed active periods from 626 to 34, but raised false openings from 6 to 45.

## Question

Can cautious persistence through slack reduce false shut indications without costing true closure time?

## Method

Compare current states_by_rule on strictly truncated observations to a candidate that keeps an already inferred open gate until eight hours since the last strong reading. Require a preceding pair of strong observations within eight hours, no observation gap longer than one hour afterward and most recent measurement within an hour. During an actual gap mark the diagnosis unknown and leave the baseline as control. Test every UTC hour with at least two preceding days available and again using stored receipt cutoff. Freeze before scoring, use original 30 m³/s threshold and no optimization.

## Measured

Measure near-term evidence by two or more strong readings during the following eight hours versus no strong readings at all, excluding singletons or incomplete hourly support. These are flow proxies, not labels for physical gate states. Count misleading shut and open indications separately by calendar month and through the storm. Require fewer errors overall and neither type worse in each month with both classes and 96 supported starts. Test source histories, changed future values, outages and true closures synthetically.

## Results

Remembering recent strong flow reduced missed active periods from 626 to 34, but raised false openings from 6 to 45.

Of 5,850 attempted historical starts 3,011 had the needed readings. None had confirmable as-of receipt evidence. Both months with strong and quiet periods lost accuracy on quiet periods.

## Physics

A lull can be tidal. Holding the gate through every recent lull can also obscure genuine stops.

## Prediction

The comparison uses overlapping measurement times and a flow proxy.

## Decision

Reject automatic extension. Check whether the preceding tide discriminates between pauses and stops.

## Limitations

The discharge is a proxy for gate activity. An actual movement log and confirmed historical receipt dates are missing. The storm contains an observation gap of 98.5 hours.

## Reproduction

Use the attached field report for commands, revision, data requirements and cutoffs. Check the archived summaries offline. Full extraction requires the original files. Use the preserved historical snapshots for exact comparisons.

## Record history

- 2026-12-27 · Registered on December 27 before testing this question.
- 2026-12-27 · Results checked on 27 December UTC. Reject automatic extension. Check whether the preceding tide discriminates between pauses and stops.

[Evidence and original files](https://tripofisch.com/sturgeon/lab-notebook/cross-channel-slack-20261227.html#evidence) · [Record](https://tripofisch.com/sturgeon/lab-notebook/records/cross-channel-slack-20261227.json)
