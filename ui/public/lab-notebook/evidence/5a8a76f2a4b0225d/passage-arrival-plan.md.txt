# How much of the five-minute transfer delay is real motion and how much is sampling?

Do shorter calls or explicit timing at the first crossing improve two-way travel timing for the same continuous network?

## Design

The native regional engine moved all registered cases to their expected branch with no loss, but all 300 second steady cases returned late under the original timing criterion. Preserve those results. Compare the existing traces with a new sequence of calls. First, use the unmodified regional engine but call it at intervals no longer than 30 seconds. For a second alternative advance the first call to the exact ray-crossing time plus 0.01 second and return to five-minute exchanges. Evaluate steady through-flow and flow reversal, both directions, both topologies and backward trajectories. Add 5 second calls as a numerical reference if practical.

Estimate the time at which a parcel re-enters the Bay using its displacement from the launch point and known local velocity only in steady uniform outlet tests. Verify displacement collinearity with the outlet normal, local geometry, no intervening reflection and agreement of estimated time with independently recorded solver event times before interpreting such a reconstruction. If backward displacement uses the entire step preserve that observation as a warning. Use the observed first return as primary. Report absolute timing, final position and agreement with reference clocks.

## Evidence and decision

Require no wrong destination, no lost mass and the original one-exchange-plus-60-seconds timing criterion. For short clocks require absolute timing error below one minute on the full steady and reversal test. Examine the reciprocal first-return marker and final position separately. No acceptance on inferred motion alone.

## Calendar and protection

Offline Sturgeon 2.1.3 experiments on the designated local compute guest, one core and 3 GiB. Use only the already documented DWR map, archived 2021 mesh, earlier development files and controlled physical cases. No 2025, C97, protected dates, operational station data, agency requests, production state or model writes. All design changes stay inside this experiment.

## Limits

The initial-contact calculation assumes the prescribed current before the first crossing. A real unsteady field would need event detection and cannot know a future crossing exactly.
