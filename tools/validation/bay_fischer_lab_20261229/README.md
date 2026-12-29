# Salt pulses in the Caltech flumes

When the speed of a river changes sharply across its width, salt in the middle can pass a bridge before the same pulse reaches the banks. A gauge attached to a bank can then read low at the main peak and high as the pulse drains. The [original Caltech measurements](https://doi.org/10.7907/8D5C-BV11) let us test that idea with actual salt, probe arrays and surveyed velocities.

**Retain the current model.** The results support measuring more than average speed at problem sites. They do not yet justify a universal replacement rule. This is a laboratory and historical field study, with no issued forecasts.

## A revealing pair

Two channels had similar open widths, depths and speeds. One had deliberately rough stone margins, the other smooth sides. A larger dispersion coefficient means more spreading. Values below are in cm²/s, as in the source.

|Estimate|Rough, 3000|Smooth, 3300|Rough divided by smooth|
|---|---:|---:|---:|
|Preferred measured estimates|4,150|282|14.72|
|Sturgeon river shortcut|2,914|4,610|0.63|
|Sturgeon parabolic shear and Deng mixing|2,678|3,480|0.77|
|Two zones using velocity variance|3,773|120|31.42|
|Integration of the traced velocity bands|3,767|369|10.20|
|Original full-section calculation|3,711|203|18.28|

Both native bulk estimates get the direction backwards. The tracer evidence favors resolving where the slow water lies. The original physical experiment and the original author's predictions are distinct. [A table and a figure disagree about the scale of one variance column](methods.md). Independent reading of the measured points supports the smaller smooth-channel estimate used here.

## How broad is the effect?

All 288 accepted trials in 21 series contribute either individual coefficients or passage moments. We give each series equal weight. The table reports the [typical multiplicative error](factors.json), the geometric mean of the ratios after putting the larger value on top. A factor of one is exact.

|Method|All 21|Six smooth rectangles|Six rough slopes|One smooth slope|
|---|---:|---:|---:|---:|
|River shortcut|6.33|52.22|1.32|16.35|
|Parabolic shear and Deng mixing|5.97|37.14|1.38|12.34|
|Vertical shear in plain rectangular channels|2.02|2.03|1.38|12.34|
|Same, plus measured velocity bands on slopes|1.72|2.03|1.15|1.31|

These laboratory channels include deliberate tests of conditions outside the river shortcut's intended range. The last alternative was closer than the parabolic formula in 18 cases, worse in two and unchanged at the single constriction. All four alternatives missed that constriction badly. The final two both overpredicted by a factor of 14.1 there. On the [actual river at Renton](field.md) the native parabolic calculation fell inside the measured range while the traced estimate exceeded it.

## Why placement matters

At the section peak the outer west probe read below the center probe in all 12 first and last rough-bank groups. The median readings were **15.5% and 141% of the section mean**, respectively. By the first sample below half peak on the way down, the bank reading exceeded the center in nine groups. Two observations in the separate field experiment at Renton show the same sign change. [See the measured contrasts](probes.json).

This is evidence for keeping a separate prediction at the instrument location. It cannot tell us how to correct a particular Delta gauge without that site's position, depth, local velocities and exchange. Gauge quality, time alignment and channel-wide salt supply remain separate questions.

## Does the full pulse improve?

For 13 measured concentration curves we compared when the salt arrived, how widely it spread and how much arrived late. Groups within a series share one vote. The first error is the mean time shift needed to align two normalized distributions. Late error is the absolute difference in fraction arriving after the observed 90th percentile, in percentage points.

|Method|Distribution error, s|Peak error, s|Late error, points|
|---|---:|---:|---:|
|Native parabolic parcels, Deng mixing|4.07|3.82|3.9|
|Native parabolic parcels, Elder mixing|3.86|3.01|3.8|
|Constant coefficient at the measured value, concentration|4.63|11.76|3.4|
|Traced velocities, uniform line dose|4.01|3.88|3.3|
|Preserve measured variance, uniform line dose|4.25|2.31|4.6|
|Preserve measured variance, dose proportional to flow|2.92|2.05|2.8|

The last result survived leaving each series out separately. It depended on how we represented the release and did worse on series 3000. At 5% higher speed the native parcels regained the peak-timing advantage. The four sections with speeds in range of the flow meter had **more** late error under the last method. The two sections below calibration contributed disproportionately to the overall improvement. See [numerical checks and failures](strips.md), [measured support](methods.md), [field evidence](field.md) and [reproduction](reproduce.md).

