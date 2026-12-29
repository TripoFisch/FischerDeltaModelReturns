# What is the unassigned inflow at junction 102?

[Sturgeon lab notebook](https://tripofisch.com/sturgeon/lab-notebook/holland-storage-return-20261228.html) · Delta salinity · 2026-12-28 · completed

Franks Tract accounted for the unassigned return. It supplied 22.2 to 23.7% of the gross water entering Holland Cut from 102.

## Question

The first source check left roughly 44 to 54 cubic metres per second of gross transfer into 117 without a channel name. Is it returned storage water, an external inflow, or a numerical remainder?

## Method

Read the 2.1.3 transport topology and water histories at node 102. Check every opening, positive external node load and bank or level boundary. Compute substep transfers using the actual outgoing flow share of 117 and the donor concentration before each update. Compare their sum with the prior unassigned volume and tracer for every five-minute interval. If the source is storage, also measure flow back to the same store and its concentration, signed over each start.

## Measured

Keep gauges, loading, initial state and solver fixed. Stop attribution if a pathway is unsupported or if an interval fails to close within 1e-5 absolute or 1e-9 of the total transfer. Require exact replication of the original station trajectories. Keep gross exchange separate from net supply. Do not add a salt source, adjust observations or generalize from one node. Identify a follow-up only.

## Results

The opening explained the entire remainder over 16,080 five-minute intervals. No positive external node input was routed to 117.

Water leaving Franks Tract averaged 67 to 144 µS/cm above the water flowing back. This opening exported net tracer in September and October and imported it on both November starts.

All four archived mixed-junction trajectories and eleven station series reproduced exactly.

## Physics

This is one of seven modeled openings into the tract. Gross exchange differs substantially from its net contribution.

## Prediction

No forecast change. The concentration contrast is a model diagnostic and needs independent field checks.

## Decision

Check how Franks Tract mixes water arriving through different openings before changing any coefficients. No promotion.

## Limitations

Match the preceding four replays at their September 3, October 3, November 2 and November 19 2026 issue times. Use the same registered hashes and exact historical inputs without post-issue assimilation. These replays, including sparse observations and historical forcing, cannot establish skill against DSM2. Do not open the protected reserve or alter the checkpoint.

The opening alone cannot establish a whole-tract budget. No direct validation of concentration at the opening.

## Reproduction

Run python storage.py --check and python -m pytest -q in tools/validation/bay_exchange_20261228. See sources.md for the archived setup.

## Record history

- 2026-12-28 · Registered before examining new results.
- 2026-12-28 · Completed on the local compute server after the 2.1.3 checkpoint. Check how Franks Tract mixes water arriving through different openings before changing any coefficients. No promotion.

[Evidence and original files](https://tripofisch.com/sturgeon/lab-notebook/holland-storage-return-20261228.html#evidence) · [Record](https://tripofisch.com/sturgeon/lab-notebook/records/holland-storage-return-20261228.json)
