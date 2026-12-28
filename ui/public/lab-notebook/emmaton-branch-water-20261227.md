# What changes in the water entering the Emmaton junction on reversing tides?

[Sturgeon lab notebook](https://tripofisch.com/sturgeon/lab-notebook/emmaton-branch-water-20261227.html) · Delta salinity · 2026-12-27 · completed

Two or more channels each supplied at least a tenth of incoming channel flow at Emmaton in 48 to 50% of the supported intervals. The mixed junction and channel cell often differed.

## Question

Could competitive inflows from another channel explain the oscillation at node 353? Do the junction and the adjacent Emmaton channel cell disagree when the flow reverses?

## Method

Save the incident channels at the endpoints of all five verification reaches, their last cell values and node concentrations, and five-minute endpoint flows. At node 353 classify the 15-minute mean signed endpoint inflows by whether channel 495 delivers or receives water. Keep slack separate. Weight incoming adjacent-cell concentrations by the incoming channel flow to estimate potential contrasts. Describe both the number of active inlets and the channel shares. Do not treat this as a solver flux or exact junction closure.

## Measured

At Emmaton report shares, contrasts and paired node versus adjacent cell and projected point errors by sign of exchange. A persistent competing supply requires at least two simultaneous incoming channels with each contributing at least 10% of channel inflow for one quarter of supported times in three cases. Compare the endpoints nearest to the Antioch, Jersey Point, Collinsville and Port Chicago gauges. Require 48 paired timestamps for a directional interpretation.

## Results

Two or more channels each supplied at least a tenth of incoming channel flow at Emmaton in 48 to 50% of the supported intervals. The mixed junction and channel cell often differed.

At node 353, channels 433 and 434 together accounted for about 92% of the incoming share averaged over timestamps. The RMS difference between the junction and the end cell on 495 was 121, 283, 444 and 179 µS/cm when 495 supplied the node and 69, 134, 170 and 93 in the reverse direction.

The exact projection reduced measurement RMS in both directions in all periods. Simultaneous inflow also cleared the screen at Antioch, Port Chicago and Collinsville. It never cleared it at Jersey Point.

## Physics

Multiple incoming channels make the mixed node a questionable proxy for a bank sensor. The competing water sources vary through the tide.

## Prediction

The direction split supports testing the channel and junction separately. The physical cause of the phase lead remains open.

## Decision

Check which branch reaches the instrument before changing the modeled exchange.

## Limitations

These are reused development periods with revised readings and some known historical boundaries. They cannot establish issued forecast skill. There is no matched new two-week DSM2 comparison.

These are time averages of channel shares. A snapshot of adjacent cells cannot reconstruct substep transport, openings or an exact solute budget. Flow direction comes from the model.

## Reproduction

Use the attached field report for commands, revision, data requirements and cutoffs. Check the archived summaries offline. Full extraction requires the original files. Use the preserved historical snapshots for exact comparisons.

## Record history

- 2026-12-27 · Registered on December 27 before testing this question.
- 2026-12-27 · Results checked on 27 December UTC. Check which branch reaches the instrument before changing the modeled exchange.

[Evidence and original files](https://tripofisch.com/sturgeon/lab-notebook/emmaton-branch-water-20261227.html#evidence) · [Record](https://tripofisch.com/sturgeon/lab-notebook/records/emmaton-branch-water-20261227.json)
