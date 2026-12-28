# Release v2.0.0 Opt-In Deep-Slot & Harbour-Pocket Layered Physics, Ontogenetic Whitefish Diet & Clam Growth Dilution, Asynchronous MOSE/Oosterscheldekering Barriers, and Godfrey-Frederick Classic Natural Streams (C149)

[Sturgeon lab notebook](https://tripofisch.com/sturgeon/lab-notebook/v200-physics-promotions-barriers-ontogeny-and-classic-streams-c149-20261218.html) · Whole-system quality assessment · 2026-12-18 · completed

Verified five opt-in v2.0.0 engine, barrier, and biology promotions plus Godfrey & Frederick's (1970) five classic natural streams in Campaign C149 (Entry #66) while preserving byte-exact default fdmr-math::layered::Block identity (baseline-identity-b.csv): deep-slot bed-shear entrainment achieved 0.0 m/s 14-day hydrostatic rest over a stepped -13.5/-24.0/-13.5 m Carquinez sill and flushed +0.8823 psu of trapped trench salt (25.3206 -> 24.4383 psu); harbour-pocket tidal-prism exchange raised upper-layer drought salinity by +0.6171 psu (cell 4) and +1.5554 psu (cell 5) while retaining the 28.83-29.11 psu deep wedge; ontogenetic whitefish diet shift cut 350 mm overshoot by -14.79% (136.27 -> 116.11 ng/g) and clam somatic growth dilution lowered concentration 10.115 -> 7.518 ug/g (t1/2 23.9 -> 16.91 d); asynchronous SurgeBarrier rules delivered a 30.0 min early-array MOSE lead and Oosterscheldekering open standing-pier drag with +2.75 m storm trigger; and Fischer's dispersion law achieved 0.761 vs Elder's 1.597 log10 decades RMSE across five natural streams.

## Question

Do opt-in deep-slot bed-shear entrainment and harbour-pocket exchange preserve hydrostatic rest while flushing trapped trench salt and lifting upper-layer drought salinity, how strongly do ontogenetic diet shift and somatic growth dilution reduce fish and clam mercury/selenium overshoot, do asynchronous barrier rules model staged MOSE and standing-pier Oosterscheldekering operations, and how does Fischer's shear dispersion compare to Elder across Godfrey & Frederick's (1970) classic natural streams?

## Method

Ran C149 on ephemeral 32-vCPU RunPod worker jj9y7o0fwyegpq after cargo fmt --check, clippy -D warnings, cargo test --release (300/300), byte-exact baseline-identity-b.csv cmp, ruff, and pytest (49/49).

Tested 14-day hydrostatic rest (exchange = 0.0) and 48-h stepped-sill trench flushing (c_slot = 0.0 vs 0.15) plus 48-step calm-drought harbour-pocket exchange (alpha_h = 0.0 vs 0.05) through fdmr_py.Layered.

Evaluated CohortBioaccumulator ontogenetic diet shift, step_benthic_filter somatic growth dilution, SurgeBarrier staged closure rules, and five published Godfrey & Frederick (1970) dispersion coefficients.

## Measured

Published longitudinal dispersion observations from Godfrey & Frederick (1970), USGS Professional Paper 433-K across Copper Creek (VA), Clinch River (TN), Powell River (TN), Coachella Canal (CA), and Atrisco Feeder Canal (NM), paired with controlled synthetic verification fixtures for opt-in Layered, BioSideCar, and SurgeBarrier kernels.

## Results

C149A-B (Opt-In Layered): 0.0 m/s 14-day stepped-sill hydrostatic rest, +0.8823 psu deep-trench flush, and +0.6171 / +1.5554 psu upper-layer harbour-pocket salt gains while retaining 28.83-29.11 psu bottom wedge.

C149C-E (Biology, Barriers & Classic Streams): -14.79% whitefish ontogenetic overshoot, 10.115 -> 7.518 ug/g clam growth dilution (t1/2 23.9 -> 16.91 d), 30.0 min MOSE async lead + Oosterscheldekering open standing drag, and Fischer 0.761 vs Elder 1.597 log10 decades RMSE.

## Physics

Default layered blocks remain untouched (baseline-identity-b.csv byte-exact). When enabled, set_slot_shear_entrainment adds bottom-shear entrainment above a minimum trench depth, and set_harbour_pockets adds tidal-prism-proportional upper-column cavity mixing weighted by 1/(1+k). In BioSideCar, ontogenetic pelagic-to-benthic prey switching and somatic_growth_per_day remain strictly seam-isolated from core hydraulics. SurgeBarrier adds min_shut_s, reopen_margin_m, open_standing, and open_coef for staged multi-inlet closure and standing-pier constriction.

## Prediction

C149A yielded 0.0 m/s 14-day max spontaneous velocity over a stepped sill (hydrostatic_pass = true) and flushed +0.8823 psu from the -24.0 m trench. C149B raised upper-layer salinity by +0.6171 psu (cell 4) and +1.5554 psu (cell 5) with alpha_h = 0.05 while keeping lower-layer salt at 28.83-29.11 psu. C149C reduced 350 mm whitefish overshoot by 14.79% (136.27 -> 116.11 ng/g) and shortened clam effective half-life from 23.9 to 16.91 d (10.115 -> 7.518 ug/g). C149D verified a 30.0 min early-array lead (60 vs 90 min) plus Oosterscheldekering open_standing = true and +2.75 m closure. C149E reproduced Fischer (0.761) vs Elder (1.597) log10 decades RMSE across Copper Creek, Clinch, Powell, Coachella, and Atrisco.

## Decision

Retain all five opt-in promotions and the classic natural-streams benchmark in Release v2.0.0, keeping default layered physics byte-identical and surfacing the Godfrey & Frederick (1970) archive page under My Dad's Experiments.

## Limitations

C149A-D exercise controlled unit/synthetic geometries rather than full multi-month field replays; field-scale calibration of slot_shear_ent, harbour_pockets, and per-inlet MOSE timings against continuous agency gauges remains follow-on validation work for v2.0.1+. Fischer's 1D cross-sectional formula still overpredicts Clinch River by 15.8x under strong dead-zone retention.

## Reproduction

Check out git tag v2.0.0 and execute python tools/validation/v200_physics_promotions_and_9region_bakeoff_20261218/run_c149_v200_physics_barrier_ontogeny_and_classic_streams.py with fdmr_py installed, verifying sha256 = 842435ada3e7aa56597da48b69deb0aed3d4f31715c93894d65f606a9b7914dc.

## Record history

- 2026-12-18 · Verified opt-in deep-slot shear entrainment, harbour-pocket tidal-prism exchange, ontogenetic whitefish diet shift, clam somatic growth dilution, asynchronous SurgeBarrier rules, and Godfrey-Frederick (1970) natural streams for Release v2.0.0.

[Evidence and original files](https://tripofisch.com/sturgeon/lab-notebook/v200-physics-promotions-barriers-ontogeny-and-classic-streams-c149-20261218.html#evidence) · [Record](https://tripofisch.com/sturgeon/lab-notebook/records/v200-physics-promotions-barriers-ontogeny-and-classic-streams-c149-20261218.json)
