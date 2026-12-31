# Independent area, width and storage evidence on Cache Creek

Registered 31 December 2026 UTC before inspecting the station survey records.

## Question

Can the USGS field measurements support a reach wave speed without choosing a delay from flood observations? Can the measured widening of a cross section distinguish conveyance from bank storage?

## Data and safeguards

Use the independent USGS channel measurements for Rumsey 11451800 and Yolo 11452500. Check the local archive first. Request the public USGS channel-measurements collection if either site is missing, truncated or lacks field-method details. Hash the input, preserve units, station and date, and report omitted measurements. The channel follows regions/sf-bay-delta/cache.json, based on USGS NLDI. Use the difference in gauge chainage. Do not fit a reach length from hydrograph timing.

Limit geometry to visits before 1 October 2020 UTC. Inspect the earliest preceding years and station coverage, and report the support before 1 October 2015 separately. Select one complete channel, positive area, discharge, width and velocity, require flow and area times velocity within 10 percent, omit ambiguous duplicate dates and flagged poor or unusable measurements where identified. Do not equate a zero reading with missing data. No observations from the later validation years, archived experiments or sealed prospective records may determine coefficients. A survey recovered after the event establishes a retrospective diagnostic only.

## Independent relationships and alternatives

For the interval 1 October 2015 through 30 September 2020 UTC fit log area and log width against log discharge. Compare the paired-median slope and ordinary least squares estimate. If fewer than 8 usable visits or less than a factor of four in discharge, add preceding visits in five-year blocks, stopping at October 1990. If still insufficient, stop with a coverage finding. Require physically credible monotone area with exponent strictly between 0 and 1 for nonlinear travel. Use the field visits together as a static calibration for these five development years. The 2020–25 holdout receives only this frozen relationship.

Use the measured area exponent in c = dQ/dA. For a reach with cross section A = a Q^b this gives c = Q/(b A). Compare with the wide-channel Manning exponent of 0.6 and the alternative limit of travel at mean water speed Q/A. Derive both alternative normalizations from the median discharge and measured area curve there. Use 20, 50, 100, 200 and 400 m³/s as diagnostic levels and mark extrapolation. Propagate the two endpoint slownesses by averaging their reciprocal speeds along the mapped reach. Compare measured width expansion and the change in the ratio of area to width. Check the sensitivity to omitting each survey and to the choice of slope estimator.

Carry the robust relationships forward only with sufficient support. Record extrapolation, variable field sections, omitted floodplain and tributary inflow, and sensitivity to survey method. These observations alone cannot establish travel times or forecast skill. Register all candidate routing assumptions before opening the verification floods.

Source for the continuity equation and celerity is the [USACE HEC-HMS technical manual, equations 2 and 4](https://www.hec.usace.army.mil/confluence/hmsdocs/hmstrm/channel-flow/muskingum-cunge-model).
