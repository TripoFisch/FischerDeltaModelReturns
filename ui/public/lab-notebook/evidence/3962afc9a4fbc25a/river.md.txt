# Replaying the river input at Freeport

Start with the [private-case conventions](reproduce.md). Retain the research study directory in the import path. The private November 19 frozen case contains the exact HYDRO input and a USGS gauge snapshot. The dated receipts identify the case and the records used. The public forecast products can be revised. Compare the hashes before using a new download for replication.

## Forecast retrieval

In an isolated public download step, without any private case mounted, fetch the NOAA [hourly deterministic forecasts](https://www.cnrfc.noaa.gov/deterministicHourlyProductCSV.php) and [hourly ensembles](https://www.cnrfc.noaa.gov/ensembleHourlyProductCSV.php). Use the code and column-identity restrictions from [the Sacramento archive study](../hefs_sacramento/README.md). Reproducible file dates are listed in the public and wide manifests. Only the first date set uses the historical November case.

```sh
python -B issued_flow.py freeport-public 2026111912 2026111818 2026111812 2026111712
python -B issued_flow.py freeport-wide 2026010812 2026012312 2026020712 2026022212 2026030912 2026032412 2026040812 2026042312 2026050812 2026052312 2026060712 2026062212 2026070712 2026072212 2026080612 2026082112 2026090512 2026092012 2026100512 2026102012
```

Use the upstream WLKC1 member distribution at each hour separately. No watershed-to-watershed member matching. The 10% trimmed mean drops the integer number of traces at each edge. Travel times are scenarios, with no assertion of a known event-specific velocity. The Lower Sacramento forecast file has no Freeport QINE column in the first seven sampled dates. Do not silently substitute a nearby site.

## Verification offline

```sh
python -B freeport.py
python -B river_tail.py
python -B river_tail.py dev
python -B transfer_flow.py
```

Check the original issue against the 1,328 quarter-hour input samples using the prescribed 24-hour offset taper and 100-sample filter. The instantaneous meter includes tidal variability. A second target uses a full 25-hour centered mean and omits four terminal quarter hours in the November case. Later measurements are for evaluation alone. Each earlier product is also scored on the November 19 launch axis. Four overlapping forecasts of one storm still count as one event. Native product rows are restricted to available leads. Compare extended forecasts on common timestamps. The 20-case screen launches 24 hours after the forecast reference time, on 15-day centers. Check the archived HTTP modification time as well as the reference time. Neither establishes the original delivery to Sturgeon.

After the final direct hour, a causal 25-hour box average of the added flow increment avoids changing earlier values. A bounded antecedent slope contributes only the change within the range of previous daily means. The post-forecast transition volume is integrated in million m³. Histories, timestamps, native lead support, signed error, largest change at the transition, record hashes and all losses are retained. Each launch counts once. The centered skill is diagnostic of background flow, separate from the raw discharge observation. No score here compares two independently issued Delta model forecasts.
