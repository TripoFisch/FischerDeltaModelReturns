# Can yesterday's weather change improve tomorrow's temperature?

Registered before evaluation on December 28, 2026 UTC.

Does warming that appears at independent stations carry into a forecast after we remove the seasonal and tidal cycles?

Use the preceding 24-hour residual change of each interior station after subtracting its solar change. Require at least three peers other than the target. Predict an additional one-day tendency from the coefficient fitted to at most 56 consecutive prior daily changes, clipped to [0,1]. Apply it to the next 24 hours and compare persistence of that displacement, decay of the displacement over a single day, and a strictly local autoregressive tendency. Fall back to solar on poor coverage. Also use the existing flatline rule. Keep target and later readings away from training.

As in delta-heat-independent-bias. Audit the last eligible training date and poison all later readings. Report the count and skill of each group excluding its largest contributing station.

Dedicated historical test on the public CDEC series for 12 Bay-Delta stations, not the existing reserved experiments. Calibrate no parameters against 2025. Use 2024 for exploratory tests and 2025 once as temporal transfer. Only as-of measurement dates are supported. Receipt times are unavailable. For each of the two years use 142 starts at 08 UTC July 1 to November 19 and 336 hours of verification through December 3. Require exactly the same valid times and at least 18 paired hours per day. Keep raw gaps, warnings and station counts. Use no centered reading filter on forecast inputs. Public forecasts, production and protected reserves are unchanged.
