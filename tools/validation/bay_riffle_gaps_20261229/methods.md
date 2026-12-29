# Launch data, reconstructed patterns and unaltered verification

## Inputs

Use the same [weather and water clocks](../bay_riffle_hours_20261229/methods.md), the [earlier inlet response](../bay_riffle_target_20261229/README.md), and 96 daily starts from August 3 through November 6. Require at least 18 readings in the final observed day and one in its final three slots. Nominal runs retain every actual gap. The two previous clock stresses withhold the last hour for all inputs independently of any gap. The civil interpretation applies the previous 1-hour shift before the autumn clock change. The separate daytime, early and periodic tests remove only downstream temperatures. Keep the original future targets at all times.

The daytime test removes six samples ending from 11 through 16 on the fixed standard clock. The early block removes the first six. The periodic case omits the hours ending at 3, 7, 11, 15, 19 and 23. Compare reconstructions of hidden readings and estimates of the previous daily mean only for launches that originally had a complete, unflagged thermometer record. This estimates how well a damaged report could be restored. It cannot establish the true value when the original report was already missing.

## Comparisons

When the day is complete all forecasts retain its observed cycle. Otherwise the previous method supplies a constant daily temperature. Subtract each complete earlier day's mean and take the median of these centred profiles for each corresponding hour, then subtract the mean of the resulting 24-hour pattern. If none of the six prior days is complete keep the previous flat estimate. Also use just the latest complete profile.

For separate alternatives, interpolate across the missing slots using a circular day, or fit an intercept and two pairs of sine and cosine terms with periods of 24 and 12 hours by least squares. Preserve observed values. Centre each completed day before adding it to the previous daily forecast.

To estimate how a missing peak can distort the mean, infer a level from measured hours minus the proposed pattern at those hours and fill only the missing slots. Repeat for interpolation and the two harmonics using each method's own reconstructed day. Add the difference between completed and original incomplete means to the forecast. The projected change stays fixed. Keep each alternative separate.

## Scores

Daily mean, hourly and sixth-warmest-hour errors use complete future days. Six-hour exposure can include separate hours or a continuous six-hour run, scored separately. Count distinct observed dates to reveal the overlap between starts. The two ±0.3°C cases modify the verification threshold comparison and other sensitivity scores only. The gauge's actual uncertainty is unknown.
