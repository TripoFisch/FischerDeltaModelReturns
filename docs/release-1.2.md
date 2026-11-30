Sturgeon 1.2 makes the viewer easier to use and to understand, and fixes what the owner found playing with 1.1. Release 1.2 is milestone 1.2.

**Live:** [San Francisco Bay-Delta](https://tripofisch.com/sturgeon/bay-delta/) and [Rhine-Meuse](https://tripofisch.com/sturgeon/rhine-meuse/). Each region has a [Help on settings](https://tripofisch.com/sturgeon/bay-delta/help/) page, its model editor and its validation page, all linked from its map.

## New since 1.1.0

- **The map gets the screen** (#176). The controls that took about 40% of the window are now a slim time strip and a **Display** button. Display opens a drawer on a desktop, or a sheet on a phone, with every control grouped (Water, Show, Seabed, Nautical charts, Map style), each group folding. The whole menu hides; the viewer remembers. Legends show only for layers that are on, and long notes sit behind an "i".
- **The time strip** (#186). **Play** is always at the left and plays from wherever the dot is: from Now it plays on into the forecast. The Last and Next 14 days buttons are gone. Each day is ticked on the green line, with its date above, at the region's own midnight, and a mark shows where now is.
- **Plain names and help** (#185).
  - X2 is now "Where fresh water meets salt (X2)", and 14 other labels are plainer, e.g. "Saltiness (salinity)", "How close to flooding (flood stages)", "Averaged over the tides".
  - Every control has a one-sentence tooltip.
  - **Help on settings** opens a key to every setting for the region: what it is, what you see (in the map's own colours), when it helps, the science in plain words, and how Sturgeon works it out. The "i" notes link into it.
- **The release shown** (#171). The viewer, the validation page and the editor show "Sturgeon 1.2.0 · build …", linked to these notes. index.json publishes `release`.
- **The model editor, below the block** (#177).
  - The interfaces between blocks are drawn and can be picked, showing what crosses each.
  - Any channel, junction, pool (Franks Tract among them), river element or interface can be picked, with its own values.
  - A search box finds a part by name or number.
  - Each Delta and Rhine-Meuse channel now publishes its Manning's n, dispersion and bed, and each gate its place.
  - Editing a single part, and carving one out as a block of its own, are next (#178).

## Fixed

- **Rivers drawn to their handoffs** (#187).
  - The Sacramento's line ran 23.5 km past DSM2 node 330 (at Sacramento, below the American River: DWR's grid starts there, and Freeport's flow enters at it) beside the Delta's own channels. It is now drawn to node 330. Its routing still runs to the Freeport gauge.
  - Cache Creek now runs through the settling basin to the Yolo Bypass reach.
  - On the Rhine-Meuse, the Nederrijn and IJssel start at the IJsselkop, the Nederrijn runs on to the tidal network below Hagestein, and the Maas runs from Lith to Heusden, so every join meets.
- **The viewer's memory** (#182, #188).
  - Playing the whole timeline held every day twice and grew to about 350 MB. It now keeps a window of days and stays at about 70 MB.
  - A running release left a record behind each time a parcel crossed a join; a 20,000-parcel Bay release now holds its engines at 48 MB instead of growing to 147 MB in 10 days. The mass balance is identical.
- **The coast at a regional zoom.** Its thousands of particles merged into a pale rectangle over the ocean; a mesh's particles now thin to the screen its water covers.
- **Deploys** always rebuild the engine. Copied files had the commit's time, so a change to the WebAssembly engine could be skipped.

## Also in this release

- **The fishing forecast against history** (#183). Importers for the Central Valley Angler Survey, IEP's surveys through LTMRdata, the Bay Study and CEDEN's fish tissue score the forecast's rules against decades of catches. The rules are not changed: the findings are on the validation page for the owner to decide. Data whose terms ask for contact first is kept out of the repository.
- **The surveys' own water** (#184): a check of the model's temperature and salinity against every tow's measurements, ready to run once the survey record and the model's kept days overlap.
- **The land drains** (#173): all three land laws scored on the fixed transport block. `soil-store` follows the measured drains far better (r 0.87 against 0.10); `prescribed` stays the default.

## Next

[Milestone 3.0](https://github.com/TripoFisch/FischerDeltaModelReturns/milestone/4): our own solver as the backbone (#179), carving blocks (#178), a region-neutral engine (#180), versions side by side (#172), and the fishing rules revised from history.

## Licence

The software is GPL-3.0-or-later, the written content is CC BY 4.0, and data keep their own terms ([references](https://github.com/TripoFisch/FischerDeltaModelReturns/blob/v1.2.0/docs/references.md)).

🤖 Generated with [Claude Code](https://claude.com/claude-code)
