# Tools

Scripts that check the repository, write its generated documents, serve the viewer in development, and test the model against measurements. None of them is part of a cycle: the model runner's code is in `python/` and `runner/`.

**Dependencies.**
- **Standard library:** the checks CI runs need nothing else.
- **The model's package** (`python/`, installed with `pip install ./python ./crates/fdmr-py`, as in the runner's `~fdmr/venv`): scripts that import `fdmr_plugins`, `fdmr_runner`, `fdmr_store`, `fdmr_adapters` or `fdmr_py`. This also brings h5py, scipy and tifffile.
- **Third-party packages** the package does not bring: `pip install -r tools/requirements.txt`.

The validation scripts are run by hand. CI does not run them, and most need data that are not in the repository (each folder's README says where to get it).

## Checks and generated documents

| Script | Purpose | When it runs | Dependencies |
|---|---|---|---|
| `check_seams.py` | Fails if a module uses another its `seams.toml` entry does not allow, a data-only module holds code, or engine code names a place | CI; before each commit | standard library |
| `references.py` | Every `ref:<key>` names an entry in `references.toml` and every entry is cited; writes `docs/references.md` and `ui/public/references.json`. `--crossref` checks each DOI's record | CI (`--check`); rerun without `--check` after changing a citation | standard library, git; `--crossref` needs the network |
| `maths_doc.py` | Writes `docs/maths.md` from the register of maths (`python/fdmr_plugins/registry.py`) | CI (`--check`); rerun after changing the register | standard library |
| `data_flow.py` | Draws `docs/data-flow.svg`, the block diagram of how data flows, from its boxes and arrows written as data | CI (`--check`); rerun after changing the pipeline | standard library |
| `params_doc.py` | Writes `docs/parameters.md`: every number the model is set with, where, and its comment | CI (`--check`); rerun after changing a constant or a region setting | standard library, git |
| `check_contract.py` | Checks the block descriptors (`regions/*/blocks/`) against the block contract (`docs/contract.md`); writes `ui/public/blocks.json` | CI (`--check`); rerun after changing a descriptor | standard library |

## Development

| Script | Purpose | When it runs | Dependencies |
|---|---|---|---|
| `dev_server.py` | Static file server with HTTP Range support (the PMTiles basemap needs it), with `--mount` for the published data | On the runner as `fdmr-dev-server.service` (port 8090); locally by hand | standard library |
| `mesh_text.py` | A mesh reach's layout as plain text, for `crates/fdmr-compute/examples/bay_release.rs` | By hand | standard library |
| `network_topology.py` | A network reach's layout as plain text, for `crates/fdmr-compute/examples/delta_release.rs` | By hand; called by `pulse_check.py` | standard library |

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
| `validation/rhine_dye/` | Measured dye clouds on the Waal and the Lek: digitized from van Mazijk (1996), a parcel simulation with groyne-field storage, and the lag rule (#27). [README](validation/rhine_dye/README.md) | By hand; `simulate.py --check` in CI | `digitize.py`: numpy, Pillow, scipy; `simulate.py`: numpy 2, `fdmr_py`; `lag_rule.py`: numpy |
| `validation/snapshot.py` | The live checks for the validation report: the ledger's skill by lead day, the newest cycle's station checks, the published experiments (#103) | By hand, on the runner | the model's package |
| `validation_doc.py` | Writes the validation reports, `docs/validation/<region>.md`, from `validation/checks.toml`, `validation/benchmarks.toml` and each check's results (#103) | CI (`--check`) | numpy, the model's package |
| `validation/satellite_turbidity/` | Satellite turbidity (HLS) against the turbidity stations (#16). [README](validation/satellite_turbidity/README.md) | By hand, on the runner | numpy, scipy, the model's package, a NASA Earthdata token |
| `validation/solver/` | Our own 1D solver against DWR's HYDRO (`match_dsm2.py`, #118; with DWR's gates operated, #120), DWR's QUAL on our flows (`qual_on_ours.py`, #120), flooded islands' openings and Franks Tract as a 2D block with wind and weed (`openings_115.py`, #115, #121), a finer grid (`resolution_41.py`, #41), and a flooded island's measured bed and mapped weed (`bathymetry.py`, `vegetation.py`). [README](validation/solver/README.md) | By hand, on the runner (needs a kept HYDRO run) | numpy, h5py, the model's package with `fdmr_py`; `bathymetry.py`: numpy and the network; `vegetation.py`: numpy and the model's package (tifffile, `fdmr_geo`) |

`validation/rhine_dye/simulate.py` drives the engine's own parcel steps through the Python bindings (`fdmr_py.reach_arrivals`, #127); its numbers are kept in `results.json`, which CI checks.
