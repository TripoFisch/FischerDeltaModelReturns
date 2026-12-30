# Is averaging air before solving the water equations equivalent to averaging predicted water temperatures?

Registered 2026-12-30T18:43:34.215611+00:00.

Can persistent daily air departures improve the weaker 24-hour changes without sacrificing the water temperature estimate?

With signed daily air errors the locally estimated persistence gave a small gain, and it did better in the later week. Holding water history constant, compare changing the input to the heat solver with combining separate solutions. Dew-point saturation, net exchange and relaxation can make the two operations differ.

Run the thermal solver on all seven development launches with three archived air trajectories. The primary is the equal mean of the regional and serial forecasts at each weather knot. The controls are the equal regional and original day-change air mean and the serial forecast alone. Compare the average of two complete predictions under regional and serial forcing as a separate forecast and recover the old regional and difference outputs first. Use the ordinary first-day regional ramp at quarter hours in both air mixtures. Interpolate the local serial and day-change terms from valid-time knots, identical to the earlier approach. Keep the same weekly dew cycle limited by air temperature, wind, cloud, flow and sources. Require receipt and source consistency, thermal balance below one part in ten million and strict cutoff supported times. Rebuild each donor forecast, thermal history and exposure with each case separately. Compare unadjusted water under the corresponding air for each and the earlier matched physical and rolling forecasts, holding and all standard checks. Treat these as development diagnostics even on a gain.

See [shared controls and decision criteria](design.md).
