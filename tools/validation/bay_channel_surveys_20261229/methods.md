# Measurements and controls

## What the numbers mean

A station crew records discharge Q, wet cross-sectional area A and water-surface width W at one visit. Mean hydraulic depth is A divided by W. Bulk velocity is Q divided by A. Where present, reported velocity is another observation, though its derivation may share inputs. A section survey does not generally describe every bend or tributary. Locations can differ from the instrument, and methods change with river conditions. The stage datum, bed slope, local flow, surveyed shape, water density and water exchange cannot be uniquely recovered from these fields. The comparison deliberately supplies the correct measured flow at prediction time.

The primary control follows the current river-routing component's channel.fit. Single-power laws in discharge give the two unknown quantities A and W. The production alternative fits a shared breakpoint in log discharge and two continuous power-law segments with a minimum sample count in each. A strong reduction in a penalized joint residual is required to retain a breakpoint. This is distinct from the explicit bench challengers.

Root mean squared logarithmic error (RMSLE) uses the natural logarithm of estimate divided by measurement on finite positive pairs. Zero is perfect. A log error of 0.1 in magnitude corresponds to a factor of exp(0.1) or about 1.105. The primary statistic takes the mean squared log error within each station, averages those values equally across stations, then takes the square root. The percentage score is the median over stations of each station's median absolute percentage error. Distributions and pooled errors are available alongside those two summaries. The compact sensitivity tables use [RMSLE, median percentage] pairs. The raw RMSE and absolute errors in the station tables use square metres, metres or metres per second as applicable.

The paired bootstrap draws stations with replacement and compares both fits on each draw. Its 2.5 and 97.5 percentiles describe sampling sensitivity within this set of stations. Discharge, width and area perturbations are separate stress tests. No field instrument precision guarantee or independence among tributaries is implied.

## Primary comparisons

The measured-flow control and variants in sv_models.py use only earlier section data, flow and, in selected cases, calendar date. The three fixed depth laws use h proportional to (Q/W) raised to 0.4, 0.5 or 0.6. These test transfer from the previous obstacle-flume result, a midpoint and wide-channel Manning scaling respectively. Earlier surveys set the intercept. A fitted exponent may use all earlier visits or two quartile anchors, with variance shrinkage toward 0.5. The same exponents with measured future width are strictly diagnostic.

Robust regressions downweight large paired log residuals. Other variants weight recent observations, include harmonic seasonality, smooth the original slope break or extend the measured range continuously with a new outer slope. The constrained one- and three-band sections bound log area slope between zero and one and log width slope between zero and the area slope. This guarantees monotone A, W, A/W and Q/A. Averaged depth can drop at inundation even when storage increases, so these restrictions deserve a test.

## Explicit cross sections

The second group separates channel geometry from the resistance law. A trapezoid has width B + Zh and integrated area Bh + Zh²/2 at stage h. A strip model integrates local unit discharge over that geometry with a common Manning-like coefficient. A hydraulic-radius alternative uses the wetted perimeter. A horizontal bench at height z can add F times max(h−z, 0) to area. Its conveyance can be full, half, inactive, proportional to the excess depth raised to 5/2, or switch from 5/2 back to 5/3 at the normalization depth. Main and bench discharges sum at one stage. These trials are steady, without a separately routed floodplain volume.

Fit in dimensionless quantities using separate training medians of A, W and Q. Invert the strictly increasing rating by bracketed Newton iterations. Compute derivatives at fixed discharge, including movement of the bench level. Fit by bounded nonlinear least squares on the two log residuals. Only admit bench thresholds within the registered central quantiles and with at least five earlier records on each side. Retain a shelf only above the fixed information-criterion gate. A jump in top width remains possible. The stress test counts any width changes larger than 50 percent in factor between predictions at 95 and 105 percent of each measured flow.

Method-aware challengers estimate typical residuals for earlier survey method and distance classes. Average over classes using training neighbors in log discharge, optionally emphasizing similar season. The later visit's actual classification is forbidden in the ranked estimates. The separate known-class result quantifies what can and cannot be explained by this limited metadata.

## What a shape error can change

At fixed Q and hypothetical common slope, travel time per kilometre is proportional to A. The Fischer longitudinal coefficient varies as (W/A) raised to 3.5. The Elder lateral coefficient varies as (A/W) raised to 1.5. sv_mixing.py checks these ratios against the native shear velocity and Fischer functions and the lateral constant. A field measurement here cannot establish actual transport time, turbulent exchange or the independent salt error.

For the station-removal diagnostic, omit the entire station's training input on its registered reach. Compare nearest-station substitution with log-space interpolation and inverse-distance averaging only on matched targets. The wider 35-station comparison is deliberately distinct from the active main and release subset.

The preflight guard and post-score time audit are documented separately from predictive scores. See design.md for the chronological ordering and each plan for its decision criteria.
