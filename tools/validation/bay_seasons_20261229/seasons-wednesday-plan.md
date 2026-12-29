# Where are the missing March weather forecasts?

Can the longer Wednesday GEFS retrospective product recover March at the originally registered two-week horizon?

## Design

The 15 March 2017 Days 10–16 object returned HTTP 404. The original routine stopped before 29 March. Both dates fell on Wednesdays. NOAA's [GEFSv12 project plan](https://ufs.epic-dev.noaa.gov/wp-content/uploads/2025/05/Copy-of-Copy-of-GEFSv12-Project-Plan-Draft-v0.0.pdf#page=33) describes a longer 35-day Wednesday reforecast. Preserve the failed receipt and original coverage.

On the same public NOAA server request at most three files, only the Days 10–35 air temperature for 15 March and the Days 1–10 and 10–35 temperature for 29 March, 00 UTC control. No retries on the original file. Keep the cumulative 350,000,000 byte ceiling across both studies. Wait three seconds between requests and stop on any failed response. No additional weather dates. Read the already archived 15 March Days 1–10 file unchanged.

Use the original clock and temperature controls, station locations, bilinear and nearest rules, and support limits. Trim every measurement used by a predictor to leads 1–336 h. Keep long-product file metadata beyond day 14 separate from included values. Do not use any additional water observations. Reapply the fully frozen weather formulas, quality and clock checks. Require the new and old nonweather traces and all November scores to agree exactly before treating the ledger as evidence.

## Evidence and decision

Report support, quantity, issue identity and cadence separately. Require all preceding weather tests including the paired-forecast decision rule without any parameter changes. Keep gains sensitive to common six-hour cadence and heat exposure separate. Do not use this post-result repair as a blind transfer.

## Calendar and protection

Study-only Sturgeon 2.1.3 research on the user-designated Proxmox guest, one CPU and 3 GiB. The first 42-day window runs 1 November to 13 December 2016 UTC. The second runs 1 March to 12 April 2017 UTC. No new field sites, 2025, 2026 stations, C97, protected dates, anonymous survey substitutions, model files or release changes. The July 2016 and July 2017 results in the earlier study are already known. Here they supply context only. All current temperature outcomes, both seasons and the November weather forecast comparison are already known. The original March weather coverage was absent. Freeze the Wednesday route and all methods before any new weather reading. This is an exploratory coverage repair, not a sealed forecast transfer. Retain the original weather and scores unchanged. There are no new water observations.

## Limits

Both water targets and both earlier November weather comparisons have been inspected. The original absence remains in the primary study. These are model reforecasts generated after issue time.
