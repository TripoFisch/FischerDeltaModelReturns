# Can we avoid blank stretches where a stream is drawn as a line?

[Sturgeon lab notebook](https://tripofisch.com/sturgeon/lab-notebook/river-line-recovery-20261227.html) · Whole-system quality assessment · 2026-12-27 · completed

Requiring a nearby mapped stream recovered 2,153 markers lost by the strict check, including 572 on the Sacramento. Both browsers showed 38,015 supported Bay–Delta markers. Another 8,355 remain omitted.

## Question

How much omitted river coverage is a mismatch between the generalised model centre and a more detailed mapped course?

## Method

On the same 50 m browser probes compare the strict shoreline to a display-only constraint within the nominal model section. Accept a mapped stream only if the centre is unsupported, its crossing is unique, follows the flow axis, is near the centre, and continuity along that stream is demonstrated. Keep mapped islands and separate channels out of bounds.

## Measured

Count omitted points recovered by reach, unsupported markers, channel switches in geometry fixtures, lateral shift bound, unchanged tracer counts and positions.

## Results

Requiring a nearby mapped stream recovered 2,153 markers lost by the strict check, including 572 on the Sacramento. Both browsers showed 38,015 supported Bay–Delta markers. Another 8,355 remain omitted.

The Sacramento retained 7,346 of 7,725 test positions. Remaining omissions include 965 on Cache Creek, 891 on the Calaveras, 885 on the Delta network and 793 on the Mokelumne. These gaps need better mapping or centreline evidence.

The crossing must lie within the nominal section and 25 m of the axis, be unique, align within 45 degrees and extend 10 m along the same segment in each direction. A mapped bank between the centre and the crossing disqualifies it.

Chrome and Edge agreed. None of the retained test dots on covered reaches fell outside the support check. The probes kept all tracer counts and retained the river tracer coordinates. They flagged 775 Bay–Delta tracer positions for inspection. Other omissions on covered reaches were 16 in the Columbia, ten in the Rhine–Meuse and one in Venice.

## Physics

This is a display constraint. It supplies neither missing channel widths nor a measured water surface. It leaves the hydraulic path and tracer mass intact.

## Prediction

No change to forecasts or score. The comparison uses the same points and support as the strict run.

## Decision

Keep the constrained display locally. Investigate unresolved tributary gaps before widening any mapped water.

## Limitations

A crossing can be a different named waterway and the local map can be incomplete. A stream centre is evidence for drawing one line only. Results exclude unmasked reaches.

## Reproduction

Use the attached field report for commands, revision, data requirements and cutoffs. Check the archived summaries offline. Full extraction requires the original files. Later retrievals can differ.

## Record history

- 2026-12-27 · Registered on December 27 before testing this question.
- 2026-12-27 · Results checked on 27 December UTC. Keep the constrained display locally. Investigate unresolved tributary gaps before widening any mapped water.

[Evidence and original files](https://tripofisch.com/sturgeon/lab-notebook/river-line-recovery-20261227.html#evidence) · [Record](https://tripofisch.com/sturgeon/lab-notebook/records/river-line-recovery-20261227.json)
