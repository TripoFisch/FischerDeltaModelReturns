# Should weather impulses age from the moment they arrive?

Registered 2026-12-30T17:49:11.665863+00:00.

Can an updated heat-transport clock improve the 2024 forecast without borrowing another river's daily trend?

The air signal already loses influence as the site retains less of a warm pulse. Its forecast contribution is also multiplied by a taper measured from the model launch. The oldest starting anomaly and tomorrow's newly arriving air anomaly need not have aged by the same amount.

Use the same open 142 historical 2024 launches and twelve gauges as yearsignal. Change only the daily GEFS air response of the restored direct method for launches with the earlier air coefficients and active weather adjustment. Keep its initial water taper, shortwave treatment, pre-2023 parameters and guards. In all cases follow the same daily temperature anomaly, computed from the three eligible GEFS air samples versus the original climate curve. Subtract only the original tapered half-pulse. Primary alternative gives each new contribution a half share upon entry and carries it with the original daily retention once, with no extra taper on the weather part. An alternative applies both prior decay factors to the age of each individual contribution as a squared daily retention after entry. A third treats relative lead confidence as fixed at the day each pulse enters, applying the original issue taper to the injected dose and retaining the original thermal decay after that. Interpolate only the resulting daily temperature contributions, from zero at issue. Preserve the disabled stations and fallback cases exactly. Test the same three error metrics, spaced starts, station, month and omission safeguards used in yearsignal against the original direct air forecast and holding, plus the earlier five-day control. No tuning to a calendar or gauge.

See [shared controls and decision criteria](design.md).
