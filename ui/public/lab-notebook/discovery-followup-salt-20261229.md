# Does the salt error near Discovery Bay persist after a tide cycle?

[Sturgeon lab notebook](https://tripofisch.com/sturgeon/lab-notebook/discovery-followup-salt-20261229.html) · Discovery Bay · 2026-12-29 · completed

The average salt discrepancy accounts for 88% to 97% of squared error at five nearby stations. Correcting all five from one earlier period helps the mean but reverses the September signal and loses a matched comparison.

## Question

Do the earlier salt offsets transfer to a later two-week period, including nearby stations the model has not used for initialization?

## Method

Rebuild the existing regional comparisons. Separate persistent and changing errors, then challenge four earlier-window assumptions with exact error moments and untouched stations.

## Measured

Every available period at the five closest gauges and across the Delta, holding comparisons, previous salt vetoes and the original matched competitor points.

## Results

From the unchanged six-date records, 912 model and station decompositions recombined to within 2.8 × 10⁻¹⁵ relative tolerance. Incomplete subperiods remain explicit. Average-level errors accounted for 88.3% of squared error at West Canal and 96.9% at Victoria Island. Bacon Island and Middle River gave 94.1% and 95.0% respectively.

For November 2 at Victoria Island, the divided basin without inertia added 584 squared conductivity units over days one and two. Of those, 580 came from the mean. At VCU on days three through five it added 631. Mean displacement added 635 and variation removed about 4.

An offset from each eligible station’s previous whole period reduced mean regional error from 433.93 to 422.58 µS/cm. Using the final day raised it to 443.03. Both beat holding in 114 of 231 periods versus 96 originally. They incurred 396 and 402 losses over 5% across overlapping lead groups, respectively.

A shared median from earlier unwithheld local sites reduced mean error across 26 nearby periods from 75.77 to 52.13 µS/cm. All five September 3 periods worsened. On October 18 Middle River moved from about 51 to 53 against 52 for QUAL. Across the full matched comparison Sturgeon fell from 14 to 13 wins in 21.

A previous-flow renewal proxy reduced the nearby mean to 64.41 µS/cm. Holding wins fell to 94 of 231, with 32 lead losses over 5%. None of the four mechanisms passed on any of the four original hydraulic arms.

## Physics

The dominant discrepancy is a supply or sustained-level signal, though an observation offset could have a similar signature. The gross renewal proxy is not a measured replacement rate.

## Prediction

An apparent mean gain can hide a change in the sign of the discrepancy. The single earlier period did not carry across seasons.

## Decision

Reject all four direct adjustments. Test earlier agreement across more than one period before considering a physical investigation of the shared discrepancy.

## Limitations

Publication time and instantaneous concentrations cannot be reconstructed from error moments. These offsets do not update the physical salt inventory.

## Reproduction

Run python inlet_salt.py with NumPy and the input directory used in the earlier pressure comparison. salt-parts identifies the original adverse cases. The regional, holding and competition rows retain each original observation mask.

## Record history

- 2026-12-29 · Registered before inspecting the new numerical results.
- 2026-12-29 · The reproduction guard stopped the first comparator pass. It had included the unaligned Emmaton row. Restored the original aligned mask before evaluating any candidate against QUAL. Retained the requirement of 21 original pairs in each window.
- 2026-12-29 · Restored all 21 aligned pairs and 233 station periods. All six output files also reproduced byte for byte after sharing the scoring functions.

[Evidence and original files](https://tripofisch.com/sturgeon/lab-notebook/discovery-followup-salt-20261229.html#evidence) · [Record](https://tripofisch.com/sturgeon/lab-notebook/records/discovery-followup-salt-20261229.json)
