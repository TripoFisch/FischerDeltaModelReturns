# Does adding the upstream thermometer help the daily Chinook temperature bands?

27 December 2026 UTC at `3804fc5d00aa0c262fcef6d8e9d047573f22be8c`.
Register after [the hourly comparison](arrival.md), before examining
daily scores. Freeze its sample, years, delays, coefficients and all
controls. Score only the temperature factor from the [fall Chinook
configuration](../../../regions/columbia/fishing.toml). No angler effort,
fish detections, passage or catches enter. This cannot establish whether
fish will be present or bite. No fishing or model change.

Follow the [earlier daily method](../longview_weather_20261227/habitat.md).
Use whole UTC dates +1 to +13 after the 03 UTC cycle. Require all 24
predictions and at least 20 observations daily. Average on the same
observed hours. Use the production band function. Report wrong bands,
missed and false warm days at 18 and 20.5 °C, RMSE and middle 80% of
signed errors, prediction count and unique dates by season, delay and
dates +1 to +3, +4 to +7 and +8 to +13. Report year differences.

Require six starts per included year with all 13 days and at least ten
distinct dates on each side of both thresholds in each pooled seasonal
window. For a daily advantage require fewer wrong categories and no more
misses or false alarms at either cutoff than the local regression and
hold at both delays in every window. Require a majority of years with
fewer wrong bands than the local regression, counting a tie as no
improvement. Otherwise report any failures or gaps and stop. Do not
use this diagnostic to cancel the hourly result or rank agencies.
