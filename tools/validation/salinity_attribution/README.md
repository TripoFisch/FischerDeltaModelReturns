# Salinity source, initial-state and tidal attribution

The fixed [plan](plan.json) defines four reused cases, eight stations and two
paired sensitivities: Martinez incoming EC and origin inventory, each at 0.9
and 1.1 times the original. No observations choose these factors. A matched
baseline must reproduce the previous EC-free trajectories and own-water hashes
exactly before the experiment is interpreted.

```sh
python tools/validation/salinity_attribution/run.py \
  --frozen /srv/fdmr-compute/salinity/frozen-20261204 \
  --consistent /srv/fdmr-compute/salinity/consistent-20261204 \
  --exchange /srv/fdmr-compute/research/river-salinity-20261204b/results/salinity-exchange \
  --out OUTPUT_DIRECTORY
python tools/validation/salinity_attribution/score.py --out OUTPUT_DIRECTORY
```

Use the native runtime on `PYTHONPATH`, one CPU and 8 GiB; reserve the research
slot and keep weather running. `--prepare-only` freezes/checks the closure.
`--event NAME` schedules individual cases; completed cases are reusable only
when full code/input/native/config hashes and artifact hashes match. New scores
cannot change this declaration. A failed event remains failed, with no tuning.

The decomposition reports mean bias separately from centered error. A fixed
M2-frequency sinusoid plus a 24-hour nuisance oscillation and linear trend
describes timing and amplitude on the same observed timestamps. M2 speed comes
from [NOAA's skill-assessment report, Appendix C](https://tidesandcurrents.noaa.gov/ofs/publications/CS_Techrpt_024_SkillAss_WLsCUs_2006.pdf).
This is not a resolved multi-constituent analysis or a NOAA compliance claim.
Weak oscillations and short support do not receive an interpretable phase.
No fitted time shift or offset is applied to a model prediction.

Regimes use fixed day groups and archived-HYDRO channel-flow signs for every
candidate. Positive and negative signs describe channel orientation, not a
universal flood/ebb convention. The archived-versus-own difference also includes
expanded geometry, transfer and preceding history; it cannot uniquely isolate
the hydraulic solver. Six earlier own-water EC/kappa variants are retained.

Sensitivity response magnitudes and shapes show what the selected source/state
changes can affect. Alignment with observed errors is diagnostic, not an
independently validated correction. Boundary/initial response collinearity is
reported because different causes can yield similar salinity signals. The MRZ
source comparison is only an ingestion consistency check against reused input
observations. Known forcing, latest-revised gauges, old geometry, depth averaging
and EC as a linear proxy remain explicit limitations.
The fixed 10% probes are not observed uncertainty bounds or a calibrated
probabilistic forecast ensemble. The archived-water reference also runs our
transport; the frozen closure contains no raw DSM2 QUAL concentration output.

The public notebook source is
`docs/lab-notebook/entries/salinity-boundary-state-attribution.json`; the page
must be updated with gains, harms, physical and predictive verdicts and the
next decision when all declared cases pass their gates.
