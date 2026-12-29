# Which side of Bacon Island carries the September error?

Registered December 28, 2026 UTC before evaluating this test.

Holland Cut explains little of September's excess at Bacon Island. Does water moving north from Highway 4 or south from Holland Cut better explain the remaining error?

Use the frozen unmodified control with 106 endpoint volumes and tracer in bay_fork_pressure_20261228/*-supply.npz per bay_exchange_20261228/inputs.json. Restrict to exact three-way observed times at Holland, Bacon and Highway 4. Determine throughflow direction when one end admits and the opposite end releases water over the preceding 15 minutes. Keep converging and diverging periods separate. Compare bias, RMSE, last reading, mean square error share, signed error change from the upstream gauge in each direction, and initial versus late conditions. Repeat with 3 and 6 hour earlier upstream readings, retaining matched times. Check which junctions supply gross inflow at each endpoint. Use all four starts as a consistency check.

Require 24 matches per group for interpretation. For a directional priority require over 60% of full-period squared error in one throughflow direction on September 3 and a larger absolute mean local change than upstream error for all three lags. Otherwise distinguish upstream supply, shared accumulation or unresolved timing. A directional association cannot prove a parcel path. No changes to mixing or water, and no selection on the reserve.

Use only the existing four 2026 development replays starting September 3, October 3, November 2 and November 19. Observe the original restart and issue cutoffs. The first three use historical boundary forcing. November 19 stops after 332 hours with sparse Bacon samples. No later gauge assimilation, protected holdout, new forecast, production change or matched DSM2 conductivity forecast. Freeze the control and station receipts in bay_exchange_20261228/inputs.json and gradient-inputs.json, including their upstream water checks. Record further data hashes before scoring. Station errors use measured conductivity in microSiemens per centimetre.
