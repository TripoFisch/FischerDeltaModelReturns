# Do the incoming saltier and fresher waters have the same temperature?

Registered 2026-12-30T15:49:12.094990+00:00.

Can temperature variation over one tidal excursion alter the density difference carried by salt, and do temperature forecasts get the direction right?

Current stratification diagnostics convert the saltier and fresher water to density at one common temperature. If saltier water is cooler, the density contrast can increase. If warmer, it can weaken. Gauge pairs taken over a tidal day are an indirect horizontal diagnostic, with no information on vertical profiles or true simultaneous end members.

Use the same seven 2026 development starts only. This is a new diagnostic, separate from the forecast gates in design.md. Pair CDEC specific conductance and temperature at the same six named station IDs, exact quarters and channels. Follow the prior accepted thermometer mask, archive hash and qualifier exclusions. Require specific conductance at 25°C in uS/cm and unflagged values from 1 through 60,000. Exclude duplicated or conflicting timestamps instead of averaging. Convert with the packaged PSS-78 helper and calculate density with the packaged EOS-80 expression. Do not correct EC for temperature a second time. Report missing and removed readings. No later observations enter any forecast.

Form disjoint 25-hour blocks after issue (100 quarters close to the two-M2 lunar day). At least 80 simultaneous pairs and no gap longer than two hours. Rank by measured salinity. Compare average salinity and temperature of upper and lower tenths by count. Use only high-minus-low salinity at least 0.5 psu. Record the separate conservative subset with both endpoints 2 to 35 psu. Keep out-of-band results explicitly approximate. Compare the density difference from the two measured temperatures against a common measured block mean. Repeat with the upper and lower fifths, and a hypothetical opposite ±0.1°C sensor error at endpoints. Report how often the absolute temperature contribution exceeds 10 percent of the common-temperature density contrast and any sign reversals.

With those measured salt endpoints and their times held fixed, score estimated density contrast from the earlier pair forecast, original channel solver and held temperature against the two-temperature reference. This uses observed salt for diagnosis only. Never report a salt forecast metric. Require lower root mean square error than the common-temperature calculation and held temperature on both ranked fractions, gains on five starts, two or more eligible stations and both salinity ranges before proposing a later paired simulation. Require at least 30 qualified station blocks in each range and 10 at each qualifying station. Report the small sample and dependence on the highest-support station. Protect all dates outside the seven starts and make no change to salt or density calculations.

See [shared controls and decision criteria](design.md).
