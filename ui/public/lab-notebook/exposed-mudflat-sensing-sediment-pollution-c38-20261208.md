# Exposed air-baked vs just-submerged bay mudflats: thermal/water-mask sensing, BioSideCar biofilm, sediment, and pollution (C38)

[Sturgeon lab notebook](https://tripofisch.com/sturgeon/lab-notebook/exposed-mudflat-sensing-sediment-pollution-c38-20261208.html) · Biological sidecar and ecological modifiers · 2026-12-09 · completed

Quantified the physical, remote-sensing, biological (BioSideCar), sediment, and pollution regime split between air-exposed and just-submerged (0.03-0.42 m) bay mudflats across a 14-day SF Bay spring-neap cycle (#296). Daytime sun-baked exposed mud jumped +7.14 C (mid-flat) to +22.11 C (upper flat) warmer than adjacent water, enabling 99.29% exposure detection accuracy (F1 = 0.9892) when fusing ECOSTRESS thermal IR with OPERA water masks. Inside BioSideCar, air exposure desiccated rooted SAV (0.95 -> 0.00) while growing diatom EPS biofilm that armored critical erosion shear tau_c 3x (0.156 -> 0.462 Pa), whereas 0.03-0.42 m just-submerged wind-wave chop amplified SSC turbidity 2.04x-5.75x (358-1,059 mg/L), stranded 63.01% of floating oil into exposed mud pores, and produced an +10.6% returning-flood porewater first-flush spike.

## Question

How can we sense exposed mudflats, and how differently do exposed vs just-submerged mudflats behave for biology, sediment trapping, and pollution?

## Method

Simulated 14-day 15-min spring-neap energy, wave-orbital shear, BioSideCar SAV/diatom-EPS, and oil/porewater budgets across 5 intertidal elevation zones (-1.40 to +0.85 m MSL).

## Measured

Live Sep 2024 NOAA 9414290 water level and NOAA 9414750 water temperature, air temperature, and wind speed.

## Results

Remote sensing: +7.14 C (mid-flat) to +22.11 C (upper flat) daytime thermal skin jump -> 99.29% fused classification accuracy (F1 = 0.9892, n=2,385).

BioSideCar & sediment: SAV dropped 0.95 (subtidal) -> 0.019 (mid-flat) -> 0.00 (upper flat) while diatom EPS raised tau_c to 0.462 Pa; just-submerged 0.03-0.42 m wave-chop amplified SSC 2.04x (mid) to 5.75x (low flat).

Pollution fate: 63.01% oil pore-stranding on exposing mudflat (0% free-floating left vs 6.37% in perm-wet model) + 11.06 ug/L returning-flood first-flush pulse.

## Physics

Exposed mud heats +7..+22 C in sunlight, desiccates SAV, grows diatom EPS armoring (tau_c -> 0.46 Pa), and capillary-strands oil; 0.1-0.4 m films maximize wave orbital resuspension.

## Prediction

99.29% fused thermal/water-mask exposure accuracy (F1=0.9892), 2.04x-5.75x wave-chop SSC amplification, and 63.01% mud-pore oil stranding vs 0% in permanently-wet models.

## Decision

Wire CUDEM + OPERA + SWOT + ECOSTRESS mudflat exposure state tracking into regional bay runners and BioSideCar (#296).

## Limitations

High wind shear on unconsolidated low mudflats (-0.65 m, only 9.1% exposure) scoured initial fluid-mud inventory rapidly before diatom biofilm established.

## Reproduction

python3 tools/validation/exposed_mudflat_sensing_sediment_pollution_c38_20261208/run_c38.py

## Record history

- 2026-12-09 · Pre-registered exposed-mudflat-sensing-sediment-pollution-c38-20261208 prior to execution on runpod-bay.
- 2026-12-09 · Completed execution and blind verification for exposed-mudflat-sensing-sediment-pollution-c38-20261208.

[Evidence and original files](https://tripofisch.com/sturgeon/lab-notebook/exposed-mudflat-sensing-sediment-pollution-c38-20261208.html#evidence) · [Record](https://tripofisch.com/sturgeon/lab-notebook/records/exposed-mudflat-sensing-sediment-pollution-c38-20261208.json)
