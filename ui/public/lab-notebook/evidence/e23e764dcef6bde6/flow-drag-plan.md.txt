# Does the New York speed correction transfer to Delta flow?

Registered December 28, 2026 UTC before evaluating this test.

Can a speed-dependent response reduce excess discharge at four different cross sections?

Use the frozen New York quadratic energy estimator on signed USGS flow, past 48 hours paired by quarter hour including only versions modified by issue. Use no post-issue data to estimate drag. Apply independently to five days and the complete model window. Check flow against direct observations and holding at each site.

Require most joint MAE and RMSE gains across starts at each gauge with no loss over 5%, no changes of sign or matched event count, crossing shifts below five minutes, median timing loss at most one minute. Check both horizons. Diagnostic only, never change node fluxes after solving.

Sturgeon 2.1.3 d4fb95ab plus the verified west_start.py baseline (bay_west_delta_20261228, bounded arm, notebook 8ff59f8e). Lock receipts and historical measurements for 2026 Aug 19, Sep 3, Oct 3 and 18, Nov 2 at 08 UTC for 336 hours and Nov 19 at 12 UTC for 332. Eight stations excluded from corrections. Development windows already seen. Leave the protected reserve untouched. Historical forcing can include later reconstructions. Starting observations stop at issue. No matched DSM2 conductivity forecasts. Local research only.
