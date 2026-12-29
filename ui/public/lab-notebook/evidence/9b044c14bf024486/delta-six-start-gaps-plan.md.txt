# What keeps Dutch Slough and Emmaton behind a held reading?

Registered December 28, 2026 UTC before evaluating this test.

After testing the prior-tide restart, where is skill consistently weak? At Dutch Slough over the whole interval and Emmaton in week two, how much of the miss survives averaging a tidal day?

Audit the 43 sites and separate the eight gauges excluded from these starting corrections. Use the six released-solver western starts, primary 25-hour mixed-pool trial and hold scores in the preceding work. Work at exact 15-minute matches. For full, week-two and day-14 windows, count RMSE wins against holding the last reading within six hours before issue. Report the median RMSE per start across matched starts with support. Partition squared errors exactly into the mean of each non-overlapping 25-hour block and deviations about that block mean. Repeat for 12.5 and 50 hours. Keep short last blocks and count missing observations. Decompose the excess over holding as well.

Require 24 matched samples per site, lead and start for comparison. Count ties within 1e-6 separately. For the two highlighted locations only, prioritize background if the block means contribute more than half the total squared error at each block size on at least four starts. Also identify when the largest contribution to the loss against persistence instead comes from within-block variation. Verify both decompositions to 1e-9 relative. No refitting, timing shifts, weighted overall grades or causal claim from this diagnostic.

Reuse frozen observations and controls for August 19, September 3, October 3 and 18, November 2 and 19 at their existing cutoffs. Both locations were identified from aggregate results. Emmaton was withheld from these starts. Operational gauge inputs can differ. No held-out forward data, activation or matched external forecast.
