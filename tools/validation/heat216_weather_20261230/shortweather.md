# How much does extended weather contribute to local water forecasts?

Registered 2026-12-30T17:02:44.515783+00:00.

Does extending weather support beyond a week lower second-week channel error compared with repeating the last complete weather day, and does either beat holding?

Temperatures in the Delta may respond to regional winds and air changes several days later. The hydrological model can forecast farther than a meteorological feed and may then repeat a day. A fair weather comparison must integrate the changed forcing into water and drainage instead of replacing already computed temperatures.

Restore every registered channel exactly against the original archived trajectory. Directly repeat the calculation with GFS air temperature and wind ending at the last available three-hour step no later than day seven. Repeat the preceding 24 hours for those two fields after cutoff. Keep the same weekly pre-issue cloud and dew-point cycle, limiting dew point by the available air temperature in each case. Use the original mixed surface law throughout and recalculate agricultural drain inputs. Additional controls truncate at three and ten days. A final sensitivity uses the earlier week's mean intraday cycle for every field without a weather forecast, retaining identical blended exchange and observed history. No subsequent verification measurements influence integration. Require the pre-issue state, weather history, water receipts and timing to match and the energy accounting to close to one part in ten million. Verify that changing the withheld weather suffix cannot alter each truncated forcing. Use the exact previous matched clocks until hour 334 or 332, keeping all prognostic draws and local holding. Score channel temperatures, not the transferred points. Require the full weather trajectory to beat seven-day truncation and holding on days eight onward, minimum five dates and majority of sites separately in the added and regular groups. Retain full, first-day and 24-hour change comparisons and all omissions. No extrapolated tail qualifies as actual weather support.

See [shared controls and decision criteria](design.md).
