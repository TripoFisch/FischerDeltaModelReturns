# Did the event-aware clock actually lose two transfers?

Two apparent event-directed failures differ from the recorded handoff by less than a billionth of a second. Do floating-point comparisons explain both?

## Design

Reopen the frozen native driver output from the arrival study without changing the Rust code, routing, launches, clock sequence or thresholds. Check the full raw table including positions, intended and observed destinations, received mass and the maximum regional balance error. Compare exact event-order assertions with a 10⁻⁹ second tolerance applied only to reconstructing elapsed time from the backward clock. Retain both strict results and all original rows.

Check that every disagreement is a backward calculation and that the absolute difference is smaller than the spacing of a few representable floating-point times at the 7,200 second origin. Keep the original minute and return thresholds. Do not recover a missing transfer, wrong destination or mass discrepancy by rounding.

## Evidence and decision

Reclassify an arithmetic decision only if the original difference is within 10⁻⁹ seconds, the corrected duration is independently supported by the raw clock, and every other original condition holds. No tuning or solver change.

## Calendar and protection

Offline Sturgeon 2.1.3 experiments on the designated local compute guest, one core and 3 GiB. Use only the already documented DWR map, archived 2021 mesh, earlier development files and controlled physical cases. No 2025, C97, protected dates, operational station data, agency requests, production state or model writes. All design changes stay inside this experiment.

## Limits

A sub-nanosecond reporting issue cannot explain minutes of actual advance or delay.
