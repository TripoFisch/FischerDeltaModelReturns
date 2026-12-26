# Frozen candidate for the later flow tests

After the 2024 screen, choose the **cut** taper on Wax Lake and a
steady initial state for the component fed by Simmesport. No roughness,
boundary, storage, forecast scoring or solver tolerance change.

* The historical [USACE channel description](https://upload.wikimedia.org/wikipedia/commons/1/16/Water_resources_development_in_Louisiana_-_USACE-p16021coll7-4814.pdf#page=53)
  puts the length of the excavated outlet at about 25 km. On this grid
  use the Calumet estimate over the central 23.68 km (8.65 km upstream,
  15.03 km downstream), blending linearly to the existing sections at
  both ends. This is an effective hydraulic approximation. Only the
  gauge was measured. The quarter-power taper scored better in 2024
  but extends much of the deep section into the lake and bay with
  steep changes in the last grid interval. Keep the cut on the grounds
  of physical extent. The square-root taper scored similarly to it.
* The default flat, motionless start spends days filling the large
  storage volume. Keep the same spin-up and actual forcing. First
  solve the isolated ungated component to steady flow under the first
  inflow and the existing initial sea level. The ordinary simulation
  then retains all unsteady storage and tidal exchange. No gauge used
  for validation enters either solve. The first week after two days
  of spin-up in each 2024 block is an extra diagnostic of the initial
  condition. It overlaps the main window and does not add independent
  observations.
* Run the controls and this one candidate on the fixed later and flood
  windows. Keep the original rule and [survey restriction](scope.md).
