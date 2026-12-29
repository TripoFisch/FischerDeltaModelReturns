# Delft flume evidence

Use Jeroen Daniëls, [Dispersion and dynamically one-dimensional modeling of salt
transport in estuaries](https://repository.tudelft.nl/file/File_2aa49ae9-355d-4a69-95ea-150ffdabcd8d#page=109).
See the physical setup in section 4.1.1, the observation threshold and footnote in
section 4.2.2, and Appendix A, especially table A.1 on PDF page 110. The original
physical work is credited to Rigter (1973) at Delft Hydraulics. This is a published
secondary compilation. Preserve the appendix values where the earlier summary
table differs. Only the experimental table is used. Coordinates below refer to the
prototype. Field measurements in Appendix B are separate.

Download the thesis separately as `$SCR/tidalflume.pdf` and use `python -B rigter.py`
on the same validation guest. Check the SHA-256 against the value embedded in the
reader. Parse the specified printed page with pypdf. Confirm that the three singleton
distances in rows 18, 31 and 32 align with the last column (PDF coordinates around
488 points, compared with 443 points in the penultimate column). Keep these as
maxima with missing minima. Preserve the misprinted number in the depth series,
assign matching parameters and limits to experiment 4, and give it weight once.

## Physical limits

A 100 m tank, 0.672 m wide and 0.50 m high, represents 64 km of a 430 m wide
estuary after scaling. The 0.8 m reference oscillation is 12.5 mm in the laboratory.
The period is 558.75 s there. Scale lengths along the tank by 640, depths by 64,
velocities by 8, time by 80, and Chézy C by about 3.16. Bars represented roughness.
The water level was imposed at the coastal end, with a saline supply, and the
upstream discharge was modulated to imitate different lengths. Full prototype
lengths and a closed tidal end are equivalent targets, without knowledge of the
actual imposed upstream time series. Lab vertical distortion matters for lateral
and vertical shear. Do not assume ordinary diffusion similarity.

Use the reported detection sensitivity of about 0.3 kg/m³, or about 0.38 ppt. The
cut in a unit tracer is 0.0003 divided by the dimensionless density contrast.
The measured flume-mouth concentration history is unavailable. Evaluate ocean
concentration and threshold sensitivity explicitly. Salinity limits are the
first downward crossing when scanning inland. Retain an empty reach if the
first cell fails the cut. The two spatial extrema are taken across a repeated
period. They do not measure a fixed-point concentration or a forecast lead.

## Flow

Solve a harmonic, damped wave between the coastal water level and fixed head-end
discharge. The fundamental friction component integrates the full signed Chézy
stress over the mean freshwater current and oscillating tide. Iterate locally on
the velocity amplitude. Report both total storage and positive inflow in m³.
For the instantaneous-excursion reference, integrate the positive half of the
simulated current at the mouth, allowing for the river. Assume all salt is
flushed between floods for that reference alone.

For the near-resonant frictionless test at 130 km the initial check against a
fixed 0.000003 relative tolerance failed. The analytic tidal response has a pole
near that length. Preserve the check with three resolutions and report the actual
discrepancy at each. Insist on convergence and an error below 0.001 at 1,024
cells. Keep the tighter test on either side of resonance. All experimental cases
include friction. Reconstruct the linear face discharges and elevations by running
the data reader above. It writes private arrays, one per distinct forcing.

