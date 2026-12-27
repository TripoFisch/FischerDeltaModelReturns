# Can we keep the thermal evidence reproducible after correcting the imports?

Registered December 27 UTC at `68beb78f869f153742be27a519d3bf39f9c14b03` after the
[Python check](https://github.com/TripoFisch/FischerDeltaModelReturns/actions/runs/52106210001/job/161118456582)
identified two unused imports. Test only the removal of json from
the Columbia paired source reader and Counter from the New York
thermometer reader. Preserve original source bytes and their published
hashes. Use the original timings, observations and forecast windows
including the full 14 days. No new observations, selection decisions
or predictions. Accept only if all recorded water and habitat results
are identical, the Python lint check passes and all original public
evidence remains available. Verify notebook, documentation and tests.
This is a code maintenance experiment only.
