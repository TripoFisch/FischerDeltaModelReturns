# South Delta and Rush Ranch forecast restart

This test separates the salt in the water at launch from the way the model
moves it. Use observations already held at issue to initialize conductivity
once, then advance the ordinary conservative transport on Sturgeon water.
Never adjust a reported station error or the verification readings. Preserve
the DSM2 run and the previously issued forecasts.

## Inputs and independence

Use the observed conductivity at Old River at Highway 4 (OH4, channel 90),
Victoria Canal (VCU, 229) and USGS First Mallard (381142122015801, 489).
Use a preceding tidal day and compare only simultaneous measured and
simulated values. Reject sparse, stale, nonpositive or implausible inputs.
No input from Bacon Island (OBI), Middle River (MDM), or the two salinity
instruments. First Mallard salinity is colocated with the USGS meter, so
Second Mallard is the independent marsh test. Report both. No stage, flow,
dispersion, withdrawals, external salinity or gate rule changes.

Use the archived December 2 drivers for the first shared issue of each UTC
day December 5–14 and the December 20 as-of drivers for December 20–25.
The two runs cover disjoint target periods. Choose the first issue with
published receipts from both models and archived input history. Exclude an
incomplete first 24 hours of driver coverage. Use every matched reading
after both publication times at nominal leads 6 through 23 hours. Include a
longer lead check wherever available. Use each station's own unit and show
paired sample counts. Missing inputs must leave the corresponding correction
off. Use the same channels for both solvers, counting Montezuma on 512.
Report the previously issued models separately from the common-driver
replays. The replays reuse older forcing and are conditional experiments.
They cannot earn a live forecast score.

## Decision before looking at candidate outcomes

Use December 5–10 for development. Freeze the selected method before
scoring December 11–14 and December 20–25. These dates have contributed
to earlier descriptive scorecards, so they are a check on the change,
not a pristine new season. Do not tune on the later results.

Evaluate the two areas separately. Require lower aggregate 6–24 hour RMS
error than both Sturgeon without initialization and DSM2 on common drivers
for the four South Delta conductivity stations or the two marsh salinity
stations respectively. Require improvement versus the unchanged solver at
the independent sites as a group in each area. Require each target to stay
within 5% of both references. Check each other conductivity station for
more than 5% deterioration against unchanged Sturgeon. Inspect each time
block, persistence and longer leads for trade-offs. Do not promote an
area with material collateral damage. A zero or negative concentration,
unexplained inventory error above 1e-8 of starting inventory, changed
water, future data use or a missing primary station blocks promotion.
Keep the two areas separable if only one qualifies.
