# Can paired water levels explain a tidal gate’s ebb and flood?

Registered 29 December 2026 before retrieving series.

Does allowing two extra openings on the ebb improve estimated discharge at a measured tidal control in Massachusetts?

USGS Herring River at Chequessett Neck Road, 011058798. Fetch public continuous 00065 both sides and 00060 unfiltered discharge over 2017-09-27 00 UTC to 2017-10-01 12 UTC. Include explicit series IDs and flags with source hashes. Do not select a filtered alternative. Stay within native support. Exact joins on UTC quarters only. If fewer than 48 matches or only one sign, stop at support audit. No calibration, no use of protected cases, no 2025 data or post-issue forecasting claim.

Use Sturgeon Device::flow for rectangular openings from the science reference ff65dbf7 or its direct scalar form where the extension is unavailable. Orient positive from land to sea. Use ft converted to metres and convert results back to ft³/s. Chequessett Neck historical invert −3.4 ft NAVD88, two 5 ft high flaps of width 6 ft 7 in and 7 ft 2 in, one 6 ft by approximately 1 ft opening. Use nominal coefficient 0.6 with 0.45 and 0.75 bounds. Compare a symmetric single sluice (control), all three symmetric, a single sluice with two ebb flaps, a one-and-a-quarter inch gap on one closed flap and a time response retaining half the previous one-way assembly estimate each quarter hour. Reset across gaps. Compare 15-minute held discharge as a separate measured diagnostic only where known.

Score paired MAE, RMSE, ebb and flood signed bias, directional absolute volumes, sign agreement and contiguous observed reversal capture within 15 minutes with unmatched model turns counted. Show UTC-day results, exclusion of qualifier-marked or unapproved samples and full ±15-minute alignment sensitivity. Retain the flap hypothesis for field investigation only if it reduces full-period MAE and signed-volume absolute error vs the single sluice and symmetric alternatives without losing sign accuracy. No tuning on this short overlap or promotion.
