# Tools

Scripts that check the repository, write its generated documents, serve the viewer in development, and test the model against measurements. None of them is part of a cycle: the model runner's code is in `python/` and `runner/`.

**Dependencies.**
- The seam and documentation checks use the standard library. The [catalogue and regional guide](../docs/README.md) also need a Git checkout. Run `python -I tools/docs_index.py` to regenerate them or add `--check` to verify them offline.
- The [full CI workflow](../.github/workflows/ci.yml) also uses the Python test extras, native bindings, Rust, Node and shell tooling. [Check the built wheel](check_wheel.py) against the Python sources after packaging changes.
- **The model's package** (`python/`, installed with `pip install ./python ./crates/fdmr-py`, as in the runner's `~fdmr/venv`): scripts that import `fdmr_plugins`, `fdmr_runner`, `fdmr_store`, `fdmr_adapters` or `fdmr_py`. This also brings h5py, scipy and tifffile.
- **Third-party packages** the package does not bring: `pip install -r tools/requirements.txt`.

Most validation scripts are run by hand, and most need data that are not in the repository (each folder's README says where to get it). CI runs the few whose results are kept in the repository and need no outside data: the dye clouds (Rhine and Maryland) and the validation reports.

Every new scientific experiment also needs a [lab notebook record](../docs/lab-notebook/README.md), opened before its outcomes are examined and completed with results, limitations and a decision. Preserve unsuccessful and inconclusive results. State physical and predictive improvements separately. Run `python tools/lab_notebook.py` to publish its browser-readable page and supporting evidence; CI checks that these files stay current. Retrospective backfills must say so.

## Checks and generated documents

| Script | Purpose | When it runs | Dependencies |
|---|---|---|---|
| `check_seams.py` | Fails if a module uses another its `seams.toml` entry does not allow, a data-only module holds code, or engine code names a place | CI; before each commit | standard library |
| `references.py` | Every `ref:<key>` names an entry in `references.toml` and every entry is cited; writes `docs/references.md` and `ui/public/references.json`. `--crossref` checks each DOI's record | CI (`--check`); rerun without `--check` after changing a citation | standard library, git; `--crossref` needs the network |
| `maths_doc.py` | Writes `docs/maths.md` from the register of maths (`python/fdmr_plugins/registry.py`) | CI (`--check`); rerun after changing the register | standard library |
| `data_flow.py` | Draws `docs/data-flow.svg`, the block diagram of how data flows, from its boxes and arrows written as data | CI (`--check`); rerun after changing the pipeline | standard library |
| `params_doc.py` | Writes `docs/parameters.md`: every number the model is set with, where, and its comment | CI (`--check`); rerun after changing a constant or a region setting | standard library, git |
| `check_contract.py` | Checks the block descriptors (`regions/*/blocks/`) against the block contract (`docs/contract.md`); writes `ui/public/blocks.json` | CI (`--check`); rerun after changing a descriptor | standard library |
| `substances.py` | Checks the substance library (`substances/*.toml`, #32): every number a substance's processes use carries a source, every bank type named is described; writes the viewer's copy, `ui/public/substances.json` | CI (`--check`); rerun after changing the library | standard library |
| `review_data.py` | Writes `ui/public/validation.json`, the validation page's catalogue of checks (#131), from `validation/checks.toml`, the dye clouds' results and each region's committed snapshot | CI (`--check`); rerun after changing a check or a snapshot | standard library |
| `lab_notebook.py` | Builds public experiment pages, evidence copies and hash manifest from `docs/lab-notebook/entries/*.json` | CI (`--check`); rerun after changing records or supporting files | standard library |
| `validation_doc.py` | Writes the validation reports, `docs/validation/<region>.md`, from `validation/checks.toml`, `validation/benchmarks.toml` and each check's results (#103) | CI (`--check`) | numpy, the model's package |

## Development

| Script | Purpose | When it runs | Dependencies |
|---|---|---|---|
| [`check_viewer.py`](check_viewer.py) | Desktop playback and trace smoke test for the [built viewer](../ui/README.md) | By hand with local data or explicit `--public-data` | Python Playwright and a browser |
| `dev_server.py` | Static file server with HTTP Range support (the PMTiles basemap needs it), with `--mount` for the published data | On the runner as `fdmr-dev-server.service` (port 8090); locally by hand | standard library |
| `mesh_text.py` | A mesh reach's layout as plain text, for `crates/fdmr-compute/examples/bay_release.rs` | By hand | standard library |
| `network_topology.py` | A network reach's layout as plain text, for `crates/fdmr-compute/examples/delta_release.rs` | By hand; called by `pulse_check.py` | standard library |

## Map data built off-cycle

Built by hand when a source changes, not in any cycle. Their outputs are the map's own files: small ones are kept in region data, and large ones are uploaded beside the basemap (`/srv/fdmr-data/basemap/`, served at `basemap/`).

| Script | Purpose | When it runs | Dependencies |
|---|---|---|---|
| `seabed.py` | The seabed (#107). It merges the bathymetry sources a region's `seabed.toml` lists, finest first, onto one datum, using water only (the basemap's own OpenStreetMap water). It writes `<region>.seabed.pmtiles` (Terrarium elevation tiles), `<region>.isobaths.pmtiles` (labelled depth contours) and `<region>.seabed.json` (sources, outlines, and the model's bed against the survey). `--only model_bed --mesh geometry/bay.json` redoes only the last of these, from the built tiles, for a new mesh | By hand, when a source or the mesh changes; the large files are uploaded beside the basemap | rasterio, shapely, contourpy, pmtiles, mapbox-vector-tile, Pillow, numpy (`requirements.txt`). Uses rasterio's own GDAL; no tippecanoe. Fetches about 4.5 GB of sources into its cache |
| `enc.py` | Chart overlays (#108). It reads NOAA's electronic navigational charts (S-57) for the cells and object classes a region's `charts.toml` names, plus boundary files such as a marine sanctuary's. It writes `regions/<id>/charts.json`, which each cycle's publish copies beside its index | By hand, when NOAA issues a new edition or update of a cell | pyogrio (its GDAL has the S-57 driver), shapely, pandas, pyproj |
| `tiles.py` | Shared by the two above: the web-Mercator tile grid, Terrarium encoding, PMTiles reading (by byte range) and writing, and vector tiles | Imported | numpy, pmtiles, mapbox-vector-tile |
| `esi_shoreline.py` | Shore types (#114): NOAA's Environmental Sensitivity Index classes, from CDFW's layer, for the box a region's `banks.toml` [esi] names. It writes `regions/<id>/shoreline_esi.json`, from which the mesh's land edges take their bank types when the reach is published | By hand, when the source changes | the network |
| `catchments.py` | The virtual gauges' catchments (#116): for each gauge in a region's `virtual_gauges.toml`, the land draining through its outlet (NHDPlus through NLDI) and what the runoff method needs. It writes `regions/<id>/catchments.json` | By hand, when a gauge is added | the network, the model's package |
| `land_units.py` | The Delta's land units (#128): each DSM2 node's land area by land type and soil, from DWR's DeltaCD inputs, into `regions/sf-bay-delta/land_units.json` | By hand | standard library |

## Checks against other models and measurements

| Script | Purpose | When it runs | Dependencies |
|---|---|---|---|
| `bay_extension_check.py` | The Bay's extension past NOAA's forecast, fitted with the last days left out and scored against NOAA's own nowcasts for them | By hand, on the runner | numpy, the model's package |
| `pulse_check.py` | The network tracer's spreading against DSM2's QUAL: one pulse released in both | By hand, on the runner | numpy, h5py, the model's package, the DSM2 build (`runner/dsm2`), the compute engine's `delta_pulse` example built (`cargo build --release --examples`) |
| `validation/bay_layers/` | The Bay's published layers (surface, middle and bed thirds) against USGS's cruise profiles (#122). [README](validation/bay_layers/README.md) | By hand, on the runner (reads the Bay step's work folder) | numpy, h5py, the model's package |
| `validation/blooms/` | The bloom forecast's rules against two surveys' measured *Microcystis* (#28). [README](validation/blooms/README.md) | By hand | numpy, pandas |
| `validation/cdfw_sturgeon/` | The fishing forecast's salinity and temperature rules against CDFW's trammel-net sets (#25). [README](validation/cdfw_sturgeon/README.md) | By hand | `fetch_edi.py`: standard library; `build_sets.py`: numpy, pandas, gsw; `analyze.py`: numpy, pandas, statsmodels, patsy |
| `validation/channel_hinge/` | Held-out test of the hinged channel shape fit against a single power law. [README](validation/channel_hinge/README.md) | By hand, on the runner (needs its store) | numpy, the model's package, `fdmr_py` |
| `validation/experiments/` | Past interventions run with and without, scored against the measurements (#33). [README](validation/experiments/README.md) | By hand, after a trial | standard library |
| `validation/fish_history/` | The fish surveys' and anglers' history brought in (IEP's surveys through LTMRdata, the Bay Study's matrices, the Central Valley Angler Survey, the food-web group's monthly means, CEDEN's tissue chemistry), and the fishing forecast's rules scored against it (#183). Data stay outside the repository; what some sources' terms withhold stays out of `results.json`. [README](validation/fish_history/README.md) | By hand | standard library; `ltmr.py`, `baystudy.py` and `rules_check.py`: pandas, pyreadr, openpyxl, numpy |
| `validation/flooded_ground/` | Ground beside the network as a flooded-area block that floods over its banks (#125): McCormack-Williamson Tract in the February 2025 flood, against Benson's Ferry's stage and the radar's water maps, alone and in our solver's network. [README](validation/flooded_ground/README.md) | By hand; `fetch_water.py` and `network.py` on the runner (an Earthdata token, DWR's inputs) | numpy, the model's package with `fdmr_py` |
| `validation/maryland_dye/` | Dye clouds on the Monocacy River, Conococheague Creek and Antietam Creek, 1967–1970, read from Nordin and Sabol (1974), through the engine's parcel steps, one release held out at a time (#31). [README](validation/maryland_dye/README.md) | CI (`check_curves.py`, `simulate.py --check`) | numpy, `fdmr_py` |
| `validation/rhine_dye/` | Measured dye clouds on the Waal and the Lek: digitized from van Mazijk (1996), a parcel simulation with groyne-field storage, and the lag rule (#27). [README](validation/rhine_dye/README.md) | By hand; `simulate.py --check` in CI | `digitize.py`: numpy, Pillow, scipy; `simulate.py`: numpy 2, `fdmr_py`; `lag_rule.py`: numpy |
| `validation/snapshot.py` | The live checks for the validation report: the ledger's skill by lead day, the newest cycle's station checks, the published experiments (#103) | By hand, on the runner | the model's package |
| `validation/rhine_meuse_tidal/` | The Rhine-Meuse tidal network on our own solver (#23): one number per quantity fitted on a fortnight, the next fortnight held out, against Rijkswaterstaat's level and chloride stations. [README](validation/rhine_meuse_tidal/README.md) | By hand | numpy, the model's package with `fdmr_py` |
| `validation/salt_wedge/` | Rijkswaterstaat's salt at several depths along the Nieuwe Waterweg and the Nieuwe Maas, the data the two-layer salt-wedge block is to be tested against (#179): `profiles.py inventory` counts each station's readings by quantity, depth and year; `profiles.py fetch` writes one station's readings, each depth apart, as a CSV outside the repository; `experiment.py` runs the layered block (`fdmr_plugins.layered`) on the network with 1, 2 and 3 layers beside the single layer, and applies the cut rule; `rjecina.py` refits and scores candidate friction and entrainment laws on Krvavica et al.'s 22 Rječina surveys (`rjecina_tables.json`, cited data). [README](validation/salt_wedge/README.md) | By hand | the model's package with `fdmr_py`; numpy; the network |
| `validation/satellite_turbidity/` | Satellite turbidity (HLS) against the turbidity stations (#16). [README](validation/satellite_turbidity/README.md) | By hand, on the runner | numpy, scipy, the model's package, a NASA Earthdata token |
| `validation/solver/` | Our own 1D solver against DWR's HYDRO (`match_dsm2.py`, #118; with DWR's gates operated, #120), DWR's QUAL on our flows (`qual_on_ours.py`, #120), flooded islands' openings and Franks Tract as a 2D block with wind and weed (`openings_115.py`, #115, #121), a finer grid (`resolution_41.py`, #41), and a flooded island's measured bed and mapped weed (`bathymetry.py`, `vegetation.py`). The DSM2 driver against HYDRO's own tables and on a whole live run (`driver_126.py`, #126). [README](validation/solver/README.md) | By hand, on the runner (needs a kept HYDRO run) | numpy, h5py, the model's package with `fdmr_py`; `bathymetry.py`: numpy and the network; `vegetation.py`: numpy and the model's package (tifffile, `fdmr_geo`) |
| `validation/spill_crosscheck/` | What floats (windage and Stokes drift on the surface current) beside OpenDrift's OceanDrift, on cases with exact answers (#114). OpenDrift, GPL-2 only, runs as its own program. [README](validation/spill_crosscheck/README.md) | By hand, with OpenDrift in its own environment; CI holds our side to `results.json` | numpy, `fdmr_py`; OpenDrift |
| `validation/storm_inflow/` | Whether virtual gauges would be false precision, stretch by stretch (#116, step 1). [README](validation/storm_inflow/README.md) | By hand | the model's package |
| `validation/survey_wq/` | The model's temperature and salinity against the fish surveys' own readings at each tow's place and hour, surface and bottom (#184). [README](validation/survey_wq/README.md) | `observations.py` by hand; `compare.py` on the runner (reads the published cycles and hindcasts) | standard library; `compare.py`: numpy, the model's package with `fdmr_py` |
| `validation/transport/` | Salinity on our own transport block beside DWR's QUAL, on the experiments and live (#124), and the land's returns as blocks (#128). [README](validation/transport/README.md) | By hand, on the runner | numpy, h5py, the model's package with `fdmr_py` |
| `validation/virtual_gauges/` | The virtual gauges on held-out storms: the curve number, SMAP's wetness and the National Water Model, its analysis and its 18-hour forecast (#116, #151). [README](validation/virtual_gauges/README.md) | By hand | numpy, the model's package |

`validation/rhine_dye/simulate.py` drives the engine's own parcel steps through the Python bindings (`fdmr_py.reach_arrivals`, #127); its numbers are kept in `results.json`, which CI checks.
