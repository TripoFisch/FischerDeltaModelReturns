# Finite mud exchange test

December 30, 2026 UTC. Start at bac46efdce3f08a0c78f3aa712ed290d44c2248f. Use the same issue, compact receipt, unchanged hydraulics and all 4,624 pairs from the sediment observation check (pairs SHA-256 a0d03952e1464e3cd4ce8a665ab0d2fb0f07b2fd4f28d9c4a33486eb88ea31e0). This is an open retrospective diagnostic with late retrievals. Use no other observations or salt holdouts. The control is the existing five-minute surface exchange. Its deposited sediment cannot return in the same step even if shear remains high.

1. At fixed hydraulics advance the suspended kg S by dS/dt = E - k S until the finite bed is exhausted. Use the analytic update capped at total suspended plus stored mud. E is the current excess shear capacity in kg/s and k the existing settling rate in 1/s. Verify against a constant column, finite inventory and subdivision.
2. Integrate excess shear in each cell at two Gauss points instead of the centre. Retain the existing reaction. This tests the threshold when a cell has near-zero mean flow.
3. Combine both changes.
4. Apply ten existing reaction substeps at constant flux to determine whether finite-step error converges toward the analytic result. This is a numerical diagnostic only.

No fitted constants. Each run must conserve water plus suspended and deposited sediment to the prior relative limit 1e-7. Require nonnegative stocks, correct sign symmetry, lower equal-site RMSE and MAE on the main comparisons, no increases of either by over 1% at any individual station, improvement both in days 1-7 and in the remaining 164 hours, and the same direction on exact hourly rows. Also report held-reading comparisons. Failure retains the prior local treatment. Success warrants another independent origin, without a public promotion.
