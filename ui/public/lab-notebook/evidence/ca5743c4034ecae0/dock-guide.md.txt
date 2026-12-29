# Side-basin exchange in the Scheldt physical model

This is a mechanism test on a distorted physical model. See T. van Kessel and J. M. Cornelisse, [Physical Scale Model Zeeschelde, Z2516, December 2003](https://www.vliz.be/imisdocs/publications/ocrd/32/133932.pdf). The source is a joint laboratory effort in Belgium and the Netherlands. Acquire the PDF in private scratch as `dock.pdf`. Check the embedded digest in dock_read.py. The plotted data are read directly from this edition using pypdf, Pillow, NumPy and pandas. No raw instrument time series or DVD is assumed.

## Measurement chain

Use horizontal scale 300 and vertical scale 150. A litre in this model corresponds to 13,500 m³ at prototype scale. A model second represents 300 divided by the square root of 150 seconds. Hydraulic similarity does not ensure the same turbulence. This study stays in tank units. All integrated volumes below are litres per 1,840 s cycle. Forcing repeated after one cycle is an approximation. Each input is an observed tidal realization. None of these tests forecasts the forcing.

- Use the four harmonics of Table 4.1 for surface elevation at the dock, with the rounded frequencies treated as integer modes. Check its extrema against Figure 4.4 and the reported starts of filling and emptying. The approximate 10 m by 1.5 m basin has 0.11 m water depth at datum. Ignore edge curvature and short standing oscillations. Level changes constrain total discharge. The reference water balance in Table 7.4 reports 531 L entering, 530 leaving. The harmonic rectangular footprint gives 584 L. Keep both scales.
- In Figure 7.8 on printed page 52, use the crossed symbols for no wall and the connected series for the wall. The calibrated vector axes have residuals below one second and 0.003 L/s. The test repeats integrations with changes of two seconds or 0.01 L/s. Count the 452 and 447 surface observations separately. Preserve the two blue published computations as distinct controls. Integrate the **net** surface discharge before deriving bottom transport from the total. Table 7.4 separates spatial signs, which cannot be recreated by separating signs only after summation. The surface estimate itself assumes that the surface particle velocity represents the upper half. A lower-layer volume is a residual, never a direct current measurement.
- Figures 5.7, 5.8, 7.3 and 7.4 use identical bitmap axes. Read exact blue pixels for river forcing and red for the separate rear gauge, taking the median ordinate per observed column. Check all four axes. The printed identifiers for 26 May disagree between plot and caption. Use its date and figure number. The last two records have a wall and a changed river instrument position. The series appear close to the lower plot limit at times. Hold the first and last values for missing edges. Only the four river-driven runs score the comparison. A separate target-only exercise reuses the plotted design salinity and cannot count as another observation.
- A surface flux trace serves both independent salinity boundary choices for each configuration. These are sensitivities to the forcing, not four independent discharge experiments. Salinity measured at the back is compared to the last section's mean and upper layer separately. A point sample and the depth average can differ. A central bottom-to-surface contrast is a scale diagnostic only. Salinity timing uses the separation of the two maxima modulo one cycle. A flat trace has no interpretable peak time.

## Calculations

```sh
for f in dock control_dock; do
  g++ -O3 -std=c++17 -Wall -Wextra -pedantic -shared -fPIC "$f.cpp" -o "$SCR/$f.so"
done
python -B dock_read.py
python -B dock_forcing.py
python -B dock_run.py main deep smooth rough small sixteen fast four
python -B aperture.py main fast small depth still coarse long tenth
python -B dock_pools.py 1 2 4 8 16
```

The mixed box uses the reference geometry. A positive rate enters the dock. Entrainment is a paired exchange of equal volumes using the report's order-of-magnitude velocity and factor 0.04. In the head test the upper and lower rates add opposite contributions of one quarter of section area times the square root of reduced gravity times depth. This corresponds to equal layers at a critical composite Froude number in the absence of tidal flow. The pool chain balances the layer volume with a compensating vertical transfer and mixes an unstable inversion. The more detailed column calculation uses the prescribed storage flow and closed end, vertical pressure shear and implicit vertical momentum and salt diffusion. Molecular floors are in laboratory units. The entrance is the same in all calculations. We did not model a deflecting wall or calibrate an extra transport to its measurements. Tests on those records are a check on missing geometry.

For aperture.py, scheme numbers add independent operations. 1 limits the two-layer exchange anomaly by the equal-layer critical velocity, 2 reduces this limit for existing flow. 4 uses one velocity head divided by the distance to the midpoint of the first cell. 8 uses an implicit local outflow term and upwind donor shear for along-channel advection. These are approximations to entrance and momentum dynamics. Full three-dimensional momentum exchange and lateral separation are unresolved. All schemes preserve total flow through the pressure constraint. A run with no buoyancy still imposes the tide and passive tracer. Small denotes 0.25 m and tenth 0.125 m. Fast halves only the timestep. Report concentration and flux errors separately. The finer result must remain physically credible, even if a coarse result looks good.
