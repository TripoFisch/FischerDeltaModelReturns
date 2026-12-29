# How many seasonal forecast checks are independent records?

Does the publication step verify each two-site case exactly once instead of counting it as two distinct issue-level checks?

## Design

After computing the two frozen ledgers the reporting step stopped at its check-count assertion, before publishing any scores. It assumed two checks for each site pair. The checks field in seasonal_score.py is one dictionary per issue and stress, already combining both sites. Preserve both inputs, the failed assertion and the original report code.

Revise the output-only guard to require all four dates, each with exactly ten specified scenarios. Require two site records under each of those forty dictionaries. Verify the new report source against the frozen source with the sole change to the count assertion. Confirm the same 80 site records and every trace from the two seasonal summaries. Do not rerun any prediction or alter any exclusion.

## Evidence and decision

Require 40 jointly formed issue checks, 80 underlying thermometer windows and exact frozen input hashes. Report the number of valid pairs separately from available sites. Stop on a second mismatch.

## Calendar and protection

Study-only Sturgeon 2.1.3 research on the user-designated Proxmox guest, one CPU and 3 GiB. The first 42-day window runs 1 November to 13 December 2016 UTC. The second runs 1 March to 12 April 2017 UTC. No new field sites, 2025, 2026 stations, C97, protected dates, anonymous survey substitutions, model files or release changes. The July 2016 and July 2017 results in the earlier study are already known. Here they supply context only. Keep both new seasons sealed until the primary and alternative calculations are registered and frozen. Use November as first transfer and March as a second frozen transfer. Any additional exploration after unsealing must be labeled.

## Limits

An issue-level record is not an independent sample of weather or gauge accuracy. Four forecast starts and two locations still define the scope.
