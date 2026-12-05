# Rejected first river build attempt

These are retained diagnostic records, not evidence for the repaired engine.
The first runner used one Cargo target directory for two source trees that both
predated the baseline compilation. Cargo reused the old native artifact when
building the repaired wheel. The wheels had different archive hashes, but both
enclosed modules had SHA-256
`7761c03e01920fef120a3e70eb740982eeb1bfd48a7ae1866b9194f5b429da48`.
Consequently both variants returned the old benchmark values. The original
runner's `success=true` meant command completion only; the later provenance
check disqualifies its repaired-model interpretation.

The raw records and the initial derived comparison are preserved here unchanged.
Use the sibling `../evidence/` records for accepted results. That rerun used
different Cargo targets, verified native-module hashes and required the old/new
analytical transition behavior before running the river benchmarks.
