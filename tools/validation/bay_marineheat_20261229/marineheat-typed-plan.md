# Can the clock certificate survive a JSON round trip?

Does the July control use the same USGS locations and sample offsets as its archived clock?

## Design

The first wrapper stopped before computing a single July prediction. All four 'locations' fields are sequences of coordinate tuples in memory and lists after JSON publication. Direct Python equality fails. The original paired offsets peaked at 0 and 53 seconds. Preserve the stopped suffix warm.sha256, response.py and summer_air.py unchanged. Record the assertion and exact type differences in a replay check.

Create typed.py, replace only the water lookup by a reader that requires strict JSON equivalence across the entire clock after serialization, and check the same ±90 second bound. Compare every arrival with its equivalent JSON reading. If additional barriers arise, log them before further action. All forecasts continue to use frozen response.py and reservoir.py.

## Evidence and decision

Require identical serialized clock objects in all four records. Reapply the original score rules without adding a single target or skipping any original check. Seal July NOAA results until the earlier studies finish.

## Calendar and protection

Research-only Sturgeon 2.1.3 tests on the user-designated Proxmox guest, one CPU and 3 GiB. No release or model changes. Use only 2016 and 2017 at the four previously named stations. No 2025, C97, interior protected dates or new USGS calls. The November and March water outcomes and July slough controls were already studied. Score all controls and alternatives from the same archived GEFS retrospective product, never measured future air. Keep any first-use pier measurements for July sealed through script freeze and a prior comparison on both transitional seasons. July pier outcomes may test seasonal transfer, not operational forecast performance.

## Limits

Serialization tests certify the identity of past clock evidence. They cannot establish field calibration or observation accuracy.
