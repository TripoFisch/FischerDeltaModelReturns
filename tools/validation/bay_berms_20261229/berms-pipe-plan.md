# How well does a constant-coefficient Sturgeon culvert reproduce a 2005 gate survey?

Does a simple partially filled round culvert explain the field response at an ungauged flap angle?

## Design

Use only the 10 May 2005 upstream acoustic Doppler measurements and hydraulic heads for Alviso pond A3W reported by the USGS. These are discharge conditional on observed head, not issued forecasts. The survey describes a 48 inch horizontal pipe, a flap gate, nearly full inflow and a loss change near 0.63 ft. The original control unit is one pipe. Do not compare three operating gates with a one-gate figure. The number of gates, calibration sensor, units, measurement scatter, failed readings and data gaps all stay explicit. No data after the documented equipment break can be assigned to the earlier clock without a time label.

Use Sturgeon’s circular pipe area and head cap at the upstream depth. Treat a full pipe and coefficient 0.65 as the fixed reference, a conventional structure benchmark used in regional pool tests. This is a diagnostic coefficient, not a claim about the gate. First alternative lowers the inflow by three inches from the four-foot crown. Also show near-full bounds of one and six inches of air gap. Second alternative uses the full section and a positive constant discharge coefficient fit only on eligible training head groups. Derive the fitted constant by least squares in discharge. Compare against the USGS fitted curve on the same supported heads. No ad hoc measurement offsets.

Report absolute and signed flow error, RMSE and median absolute error, support, influence of single points and sensitivity to one marker radius of x and y. Use unweighted recovered point pairs with no duplication of hidden symbols. Separate head bands below and above 0.63 ft. Report all identifiable observations. Include errors against PONDCALC only as an in-sample calibration comparison. If the plot cannot separate paired observations, report the missing sample and retain only supportable comparisons. No extrapolation past the graph as a field prediction.

## Evidence and decision

Require exact reference discharge and no reverse flow under the configured one-way setting. Check code agreement with the compiled Sturgeon pipe law when supported, otherwise verify the formula and dimensions independently. Require at least 5% lower RMSE in both the full and higher-head sets and no increase at low heads to support an alternative. Any fitted constant requires disjoint training and evaluation head groups. Treat the score as diagnostic if observations cannot establish a robust sign.

## Calendar and protection

Offline Sturgeon 2.1.3 research on the designated local model guest with a single CPU and 3 GiB memory, except the isolated public document retrieval. Earlier 2021 Bay geometry, 2022 aerial inspections, 2026 DWR map and model inputs are already approved for development. Reserve the 2005 measured discharge graph for a frozen equation test, if recoverable. No 2025, C97, USGS API calls, new operational or protected station series. Preserve all historical inputs, releases and configurations. No website, live map or production changes.

## Limits

This is a measurement-conditional structure test. The survey was used to calibrate PONDCALC and informs these choices. It cannot be an independent field validation or determine how many gates are open today.
