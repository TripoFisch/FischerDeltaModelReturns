# What is the unassigned inflow at junction 102?

Registered December 28, 2026 UTC before evaluating this test.

The first source check left roughly 44 to 54 cubic metres per second of gross transfer into 117 without a channel name. Is it returned storage water, an external inflow, or a numerical remainder?

Read the 2.1.3 transport topology and water histories at node 102. Check every opening, positive external node load and bank or level boundary. Compute substep transfers using the actual outgoing flow share of 117 and the donor concentration before each update. Compare their sum with the prior unassigned volume and tracer for every five-minute interval. If the source is storage, also measure flow back to the same store and its concentration, signed over each start.

Keep gauges, loading, initial state and solver fixed. Stop attribution if a pathway is unsupported or if an interval fails to close within 1e-5 absolute or 1e-9 of the total transfer. Require exact replication of the original station trajectories. Keep gross exchange separate from net supply. Do not add a salt source, adjust observations or generalize from one node. Identify a follow-up only.

Match the preceding four replays at their September 3, October 3, November 2 and November 19 2026 issue times. Use the same registered hashes and exact historical inputs without post-issue assimilation. These replays, including sparse observations and historical forcing, cannot establish skill against DSM2. Do not open the protected reserve or alter the checkpoint.
