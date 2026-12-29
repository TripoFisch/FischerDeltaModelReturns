# Source and measurement support

Hugo B. Fischer, [Longitudinal dispersion in laboratory and natural streams](https://doi.org/10.7907/8D5C-BV11), Caltech doctorate, 1966. The [repository record](https://thesis.caltech.edu/9180/) links to the [original dissertation](https://thesis.caltech.edu/9180/01/Fischer_hb_1966.pdf). The [acquisition receipt](source.json) pins the exact copy. The script and notebook contain measurements, reconstructed coordinates and original calculations. The scan remains at Caltech.

The river comparison also uses Fischer's [USGS Professional Paper 582-A](https://doi.org/10.3133/pp582A), 1968. That report describes **the same** 1965 low-flow field work. It is a second source for experimental details and an alternative historical analysis. It supplies no additional independent season or river.

## How to check the transcription

Page numbers below count PDF pages from one, including the title and front matter. From p. 70 onward subtract 15 to find the printed page. All computations convert centimetres or feet to metres, second moments to seconds squared and dispersion to m²/s. One ft²/s is 0.09290304 m²/s.

|Evidence|PDF pages|Use|
|---|---|---|
|Table 2, flume geometry and insert|70, 74, 88–89, 99, 128, 132–133|[Dimensions](fc_data.py) and [SI ledger](geometry.json). Nominal widths 10.5 inches, 33.5 inches and 110 cm. The 45° insert has bottom widths of 15, 12.5 and 7.5 inches.|
|Tables 4–7, 12–15 and 22|94–98, 114, 116, 130|[Published per-run coefficients](fc_repeat.py) for 167 trials, grouped by probe placement. Run 1213 has a smaller downstream variance and a negative estimate. It stays in the analysis.|
|Tables 9–11, 19–21 and 23–28|103–104, 110, 122–124, 140, 142, 144, 146, 148, 150|[121 replicate passage times and variances](fc_groups.py) grouped by release distance. Five records in 2306–2310 were flagged unusable in the original work. No extra record was invented for the 3400 numbering discrepancy.|
|Figures 21a and 39a–44a|111, 141, 143, 145, 147, 149, 151|[Velocity bands](fc_trace.py) and [uncertainty checks](isovels.json). The figures show contours interpolated from velocity measurements.|
|Appendix III|252, 259–265|[Thirteen group mean pulses](fc_pulse.py) and [two probe contrasts](fc_probe.py) on rough slopes. Concentrations have arbitrary units. The injected amount was increased between groups. Compare shapes and relative levels only.|
|Tables 32–35 and related equations|207–221|[Time support](dimensions.json), vertical-shear normalization, paired sections and the reference choices for the sloped channels.|
|Table 29, Figures 61–62 and analysis|160–161, 174–176, 185–189|Low-flow field conditions, bridge coordinates, timing, transect geometry and concentration contrast. See the [separate field audit](field.md).|

In the 40 m flume, probes remained fixed while the injection trough moved. Groups at different distances are different injections. Mean speed was derived from tracer travel time in important cases (pp. 99, 112, 139). The available Venturi checks reportedly agreed to within 5%, with series 3200 and 3400 below the calibrated flow range. A good centroid match therefore tests consistency only. It cannot establish independent skill.

## Replication and uncertainty

Within each distance group, [the resampling calculation](fc_repeat.py) draws 2,000 bootstrap samples with replacement and separately omits each end-group run in turn. For the earlier series the unit is one printed coefficient, resampled within a placement group. These intervals describe repeat sensitivity only. Common calibration, uncertain geometry, injection timing and changes between experiments are not captured. Equal weight by placement explains why the 1600 printed average differs from a pooled trial mean.

For two observation distances the change-of-moment calculation is

`K = U² (var₂ − var₁) / (2 (t₂ − t₁))`.

A straight line through all available group centroids and variances is a second calculation. Neither must agree with a coefficient inferred from steady concentrations or a propagation fit, particularly near release. The [support file](support.json) preserves the primary and alternative estimates. Sample-point trapezoids reproduce the 13 mean concentration integrals within 0.17%, the centroids within 0.15% and the variances within 2.28%. Piecewise-linear quadrature is supplied separately.

For 11 of the 12 multi-distance series the endpoint moment estimate agrees within 1.5% with the reported moment coefficient. **Series 3300 is different.** The ten printed variances in Table 11 yield 2,843 cm²/s. The table footer, Figure 21b and Table 35 all report 282. The [independent figure reading](fc_variance.py) uses centers of observed circles, excludes the dashed routing line, calibrates horizontal ticks every five seconds and allows a slight slope in the zero line. Relative units within each pulse suffice. Approximate crop at scale 2.85 with fractional bounds (0.12, 0.305, 0.917, 0.868).

* The three group variance estimates from those circles were 2.62, 6.56 and 11.33 s². The corresponding average printed replicate values were 27.70, 72.30 and 122.67.
* From the figure the endpoint estimate was 261 cm²/s and the final-pair estimate was 278. Moving each center by up to two pixels and the baseline by one pixel gave an approximate 254–270 range for the first estimate. That exercise cannot account for unplotted late mass.
* Dividing the printed variances by ten as a sensitivity gives 284. This is consistent with a scale discrepancy. No original units or observations have been silently replaced. The literal, rescaled and omitted alternatives are retained in [the sensitivity results](sensitivity.json).

## Long-time alternatives

The [native functions](fc_model.py) use SI values. The shortcut gives 0.011 U² W² / (d u*). The parabolic velocity law gives c² U² W² / (472.5 ε). These are equal under ε = 0.23 d u*. The implementation also allows the Deng transverse exchange law. We call each routine explicitly, without assuming that every Sturgeon reach uses any one method.

For rectangular cases without deliberate side obstructions, one fixed alternative uses 5.93 d u* for vertical shear. A separate sensitivity applies 0.404 d u* / κ³ where κ is reported. The 0.58 coefficient in Table 33 was inferred from these very experiments. That relationship is included only as retrospective context. Series 1500 assumes κ = 0.36.

For rough bottoms the reported shear is the bed value. Using r = W d / (W + 2d), we approximate the overall shear by multiplying the reported value by sqrt(r/d). Reported sidewall corrections and roughness make this an approximation. For 3300, r comes from the reported overall shear and slope. We compare the dimensionless quantities directly, rather than adjusting a width to close the difference. A narrowing sensitivity uses the throat width of the 1600 boards throughout. It cannot describe expansion and recovery.

For the sloping banks the effective width is twice the reported characteristic length. For 3300 it is the open width in Table 34. For the two ideal alternatives set v to the measured cross-section velocity variance divided by U². A positive power law has relative speed (1 + 1/n)(1 − |η|ⁿ), with n = (1/v − 1)/2 and η between −1 and 1. A moving core alternative occupies fraction 1 / (1 + v) and carries all the flow. Their normalized steady integrals K ε / (W U)² are 1 / [6(n + 3)(2n + 3)] and [v / (1 + v)]² / 12. The bed adjustment subtracts a vertical log-law variance (u*/0.41)² with a zero floor and adds 5.93 d u* to the final estimate. This tests an assumption about vertical variance. It does not establish a measured partition.

For the time criterion, T = 0.404 d / (κ u*) for vertical shear and T = 0.30 l² / (r u*) for lateral shear. The source suggests t/T > 6 for a one-dimensional approximation. The reported characteristic distance l includes about half the rock area in the rough sections. Equation 90 uses variance times T. The 3300 lateral time estimate is a sensitivity because its spread is not necessarily dominated by lateral shear.

See [strip integration](strips.md) for the numerical implementation and the [replay instructions](reproduce.md) for the source links, checksums and computation order.

