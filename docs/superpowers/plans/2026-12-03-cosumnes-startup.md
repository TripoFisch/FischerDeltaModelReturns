# Cosumnes startup implementation plan

**Goal:** Initialize carried rivers without the artificial hydraulic transient that stops the 21-day #227 replay, preserve their given inflow and joining-node stage, and verify before deployment.

**Architecture:** Replace independent normal-depth guesses with an upstream sweep solving the existing solver's steady discrete momentum equation at constant flow. Keep the downstream node's actual stage. No solver, section, forcing or timestep changes.

**Tech stack:** Python/NumPy initialization, native Saint-Venant regression tests, runner scratch replay.

- [ ] Reproduce the dry-point failure with the built Cosumnes sections at the replay's low inflow; add a constant-flow and water-budget regression.
- [ ] Implement and test the steady profile using the solver's end-point quadrature, including section transitions between river reaches. Reject invalid boundaries rather than substituting water.
- [ ] Run native regression tests and independent review; publish the fix through CI.
- [ ] Replay the same full 21-day HYDRO window in scratch on CT 705, holding the cycle lock, and inspect runtime, memory, transport mass, EC and published geometry before deployment.

Evidence: the original isolated river dries after about 80 seconds even at a 3-second timestep. Initial discrete momentum residual reaches 0.8 m3/s2. A prototype profile solving that equation holds the same 2.288 m3/s flow for one day at 300-second steps to floating-point precision. The joining node remains at 1.458747 m.
