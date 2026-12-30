# Can an offshore forecast recover after losing its coordinates?

Registered 2026-12-30T19:30:43.876855+00:00.

Will requiring each hourly field to identify its location, time and sampled depths prevent a malformed file from blocking future forecasts?

The three-dimensional current, salt and heat layers need horizontal positions, a clock and depths. A free-surface elevation uses the same horizontal positions and time without a depth axis. Presence checks cannot establish that coordinates coincide.

## Design

Use a local copy of sea.py at 09d0fc6902d93c6a4c104b9246afa9932ac7e137 as the control and one isolated candidate. Require longitude, latitude and time for all hourly products. For datasets with 3d true or unspecified also require depth. Apply the existing reader's required-key check at ingestion and assembly. Leave explicit validation of present coordinates, reading of physical variables, the static mask, missing water rules and publication clocks unchanged.

Use only the repository's synthetic netCDF fixture under the Rhine-Meuse configuration in temporary directories. Start from a complete publication at hour 0, extend its forecast by one day, and remove one required axis from each product in turn. Cover all 15 omission pairs both as new responses at hour 10 and as files previously fetched at hour 9. At hour 10 the old bytes and latest pointer must survive. Reject new invalid responses before registration. Mark invalid older files for retry. At hour 11 only the affected product should be fetched and restored. The check clock must remain hour 9 or 10 according to the surviving sources. Verify normal level processing without depth, rejection of shifted horizontal axes and mismatched depth, and the prior synthetic refresh, missing-field, outage and depth tests. Retain the original control's failures and passing cases.

## Decision and limits

Recommend the candidate for integration only if all omission and safety controls pass, the existing synthetic tests pass and the unmodified control demonstrates a failure. Otherwise hold. Do not alter the physical solver, production cache or source package. No real observations, issued runs, protected dates or private data are used. This checks recovery behavior. There is no estimate of forecast skill. Long outages spanning another refresh and publication status are separate questions.

## Frozen sources

SHA-256 at registration from the specified commit.

- `python/fdmr_runner/sea.py` — `877ec8e9ba8119258d385437c138dfc33a3aa4bcd6181daed29774567f0d3ef1`
- `python/fdmr_adapters/cmems.py` — `cdd4221585a7551a256dca20d311e63d5af1dcf0cbe05a369a5faff0394622d4`
- `python/tests/test_sea.py` — `7593e64a61aa15fecc4830699dcd25ed93ad8978fc5bb7c1b279186a4605c930`
- `python/tests/test_sea_component_retry.py` — `8fd0bd7b1ed3017a2f8b3af70f1b2ba4b3e99f35b0d8b0b9c0ab13768a1b7e6a`
- `python/tests/test_sea_refresh.py` — `b366caa49d08e72b2d8fe527865125b46f79c1517852faf22ecb03e15e8c16f5`
- `python/tests/test_sea_outage.py` — `8eeff582e7f2743aed86ad0d7518b4b7746757b106eeba0cfc1d4cdc406c460e`
- `regions/rhine-meuse/sea.toml` — `334e3f8ab04b1e6518242c462b016b0187b201803e67bc3c36ab75f92f47d15f`
