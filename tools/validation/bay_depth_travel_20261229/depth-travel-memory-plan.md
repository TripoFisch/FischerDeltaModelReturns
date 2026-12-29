# Should a level correction persist when tides dominate the station?

A fixed prelaunch level shift was strong at Port Chicago but poor outside the seven comparison sites. Can the prior tide distinguish persistent offsets from migrating fronts?

## Design

Measure the prelaunch weekly variance explained by the tied daily and twice-daily tide without fitting a trend. Adjust the variance denominator for a minimum sensor tolerance of 5 µS/cm or three percent of the mean, whichever is larger. Use this bounded fraction to interpolate from the five-day fading correction toward a persistent correction. Hold the fraction fixed after launch. Controls use either endpoint. Compare stronger and weaker persistence with squared and square-root fractions.

Compare against an independent three-cycle agreement measure. Estimate each previous 25-hour level difference from the simulated opening cycle. Reduce each by the same tolerance and retain only the signed contribution shared by all three. Add the shared part as a persistent shift while allowing the remaining shift to die out. Test this alone and weighted by the tidal fraction.

Keep the historical oscillation alone and separately add half the complex astronomical response correction. For a negative control use the reverse of the prelaunch variance fraction. No site names, measured future observations or skill scores determine the weight. Keep fallbacks, earlier hold and DSM2 pairings as before.

## Evidence and decision

Require a decrease from the five-day control in the full screen, the other 35 gauges and both DSM2 subsets, checking wins as well as RMS. Test gains against the prior equal harmonic step. Inspect changes greater than five percent and Port Chicago failures, including measurement scale and lead.

## Calendar and protection

Source 11ecb000cd886c7cc8649b5db1c8aeabf468ec70. Independent transfer solely on previously examined open research cases oct03, oct18 and nov02 of 2026, the prelaunch week per case and the original verification clocks. No external requests or new data. No access to the frozen reference package, gate studies or protected windows. Compare published aggregate competitor evidence only where eligibility is verified. These earlier cases are development tests.

## Limits

A weekly variance fraction conflates the geometry of a front with meter noise and seasonal freshwater change. A high ratio cannot establish a persistent bias. The candidate is conditional on historical hydraulic forecasts.
