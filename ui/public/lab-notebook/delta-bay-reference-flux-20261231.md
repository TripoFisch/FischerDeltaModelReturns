# Does the Bay take the water and salt its reference channels deliver?

[Sturgeon lab notebook](https://tripofisch.com/sturgeon/lab-notebook/delta-bay-reference-flux-20261231.html) · Bay and coastal interfaces · 2026-12-31 · completed

A private transfer calculation balanced the original Delta supply through 14,899 Bay and coastal cells. It required 21 changes near tide reversals and a temporary 9.12 mm stage change. The original Bay-to-coast mismatch remains.

## Question

Can the original Bay take exactly the water its Delta channels supply while keeping the salt and temperature carried by each incoming or outgoing stream?

## Method

Start with the original 31 December 2026 01:15 UTC issue. Keep the earlier Sturgeon pressure correction out of this trial. Compare each channel with the changing depth and current across the Bay openings. Track flow into the Bay separately from returning flow.

Use the matched 04:45 Sturgeon issue to check the same inlet rule independently of the original network choice. Keep the original remapped SFBOFS forecast from that later cycle as a control. Verify its delivery time, mesh and water level. Never mix the two issues or use later observed water.

Route the change through a graph with one node per wet triangle. Constrain both directions of each shared face. Find the passages with just one way out, test the maximum flow each can carry, and check whether the issued tide turns around each disputed sample.

Check the original and restored signed flows with independent quadrature. Save and reload the native transfer, verify the water and scalar budgets and test whether a missing, altered or unsupported input leaves the original fields intact.

## Measured

Use 336 hourly samples after delivery for the reference issue. The first 43 hours fall within the original Bay source horizon, the remaining 293 in its continuation. For the later issue, 45 hours share the verified NOAA source. Test all 25 mouths and 36 inlet edges in both cases. Net RMS first sums the signed flow differences across the channels at each hour.

Check water transfer through 20,519 internal or open faces and 14,899 control volumes, including the 66 paired coastal edges. Keep signed direction, peak velocity and kinetic energy limits separate. Check how much salinity and temperature cross each face with the moving water, including the scalar held temporarily in storage.

## Results

The original integrated-depth discrepancy was 134.852 m³/s net RMS. The matching reference network and traditional midpoint convention differed by only 1.929 m³/s. Full-precision geometry improved the midpoint result to 0.113 m³/s but left the integrated mismatch at 136.765 m³/s.

Scaling the entire signed velocity around zero created large jets. Smooth quartic and sixth-degree profiles altered local direction. Separating the entering and leaving streams balanced all 8,400 reference channel-hours while preserving their conditional concentrations. The independent check found a worst inlet residual below 0.000001 m³/s.

In the later issue, the remapped NOAA control differed from the matching network by 1,968.686 m³/s net RMS. The published Bay differed by 154.620 m³/s. The new inlet rule balanced 1,124 of 1,125 cases with unchanged directions. Channel 459 required a whole-profile reversal after both issued series showed the tide turning. The alternative uniform replacement changed the transported concentration.

The first global correction changed direction on parts of 418,283 face-hours. Simple directional weighting then failed at 168 hours. Two independent constrained solvers found eight incompatible hours. All eight had a one-edge passage with too little capacity. Holding the excess in just the adjacent cells exceeded the local tide excursion in 17 cell-hours. The broader storage alternative needed as much as 1.08 m of extra stage and also failed.

The conditional trial allowed 21 supported reversals. One further transient near 38.18405 N, 122.05458 W had no supported reversal. Instead, 57 connected cells could temporarily hold 6,326 m³ across 0.694 km², a 9.12 mm rise, and repay it one hour later. The largest velocity change fell from 0.849 to 0.0545 m/s. All 336 hours stayed within the one-percent peak and energy limits.

Readback checked 5,006,064 cell-hours. Maximum imbalance was 0.0000153 m³/s per cell and 0.00000137 m³/s in the added offshore transfer. Fifteen fallback checks passed. Both stored scalar proxies returned to zero at the end.

## Physics

Both inlet budgets closed against their own imposed targets. The complete reference route required explicit tide and storage hypotheses. Its untouched absolute coastal mismatch still needs investigation.

## Prediction

No new paired observed forecast score. The NOAA comparison concerns transfer into a different network.

## Decision

Keep the native transfer separate for research. Reconcile the existing coastal mismatch and test stage and tracer response before any public use.

## Limitations

The input discharge is imposed. This verifies numerical consistency and cannot establish better forecast skill than NOAA, DSM2 or any measured current. The later control is a separate forecast of many of the same hours. Only the original issue had matching coastal data.

The stage change is a first-order capacity test. The original levels were left untouched. The earlier rule allowing no turn still fails. The additional limit tying all local speed changes to the biggest inlet change failed at 118 hours. Narrower passages can require greater acceleration.

The inherited absolute Bay–coast mismatch remains 147.074 m³/s net RMS. The trial balances only the added transfer there. Salinity and temperature times discharge are transport proxies. Concentrations were not advanced through time. No oxygen, biological, sediment or fisheries forecast was tested.

The native transfer must be kept separate from the original browser vectors. Applying its two sign weights as ordinary midpoint velocities would raise the old midpoint net RMS to 102.313 m³/s.

## Reproduction

Follow README.md with the two immutable paired issues and their authenticated input receipts. audit_reports.py checks the saved evidence and synthetic controls without opening any private forecast.

## Record history

- 2026-12-31 · Registered before testing the unmodified reference fields at 2026-12-31T08:59:37+00:00.
- 2026-12-31 · Registered the 04:45 Sturgeon control after confirming availability at 2026-12-31T09:01:25+00:00.
- 2026-12-31 · Registered geometry and level precision tests at 2026-12-31T09:03:41+00:00.
- 2026-12-31 · Registered two conditional treatments for a one-direction mismatch at 2026-12-31T09:04:50+00:00.
- 2026-12-31 · Registered full Bay and coastal routing of the reference correction at 2026-12-31T09:06:25+00:00.
- 2026-12-31 · Registered the extra hourly criterion and tracer budget verification at 2026-12-31T09:10:12+00:00.
- 2026-12-31 · Registered primal feasibility and change-amplitude tests at 2026-12-31T09:10:47+00:00.
- 2026-12-31 · Registered one-edge network analysis, tide reversal and storage alternatives at 2026-12-31T09:12:38+00:00.
- 2026-12-31 · Registered moving reversal and wet-cut speed comparisons at 2026-12-31T09:15:53+00:00.
- 2026-12-31 · Registered a connected-reach storage comparison and conditional phase gate at 2026-12-31T09:17:38+00:00.
- 2026-12-31 · Registered restricted support for a transient whole-reach mismatch at 2026-12-31T09:18:39+00:00.
- 2026-12-31 · Completed both paired issues, the 336-hour reference route and the readback checks. Preserved failed criteria and the independent coastal mismatch.

[Evidence and original files](https://tripofisch.com/sturgeon/lab-notebook/delta-bay-reference-flux-20261231.html#evidence) · [Record](https://tripofisch.com/sturgeon/lab-notebook/records/delta-bay-reference-flux-20261231.json)
