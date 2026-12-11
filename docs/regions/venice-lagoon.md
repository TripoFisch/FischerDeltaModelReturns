# Region #6: Venice Lagoon (`Laguna di Venezia`) & the Four MOSE Storm-Barrier Arrays (`venice-lagoon`)

Models the `415 km²` active open-water and intertidal `velme`/`barene` basin of Venice Lagoon on **`ZMPS`** (*Zero Mareografico Punta della Salute*).

## Key Hydrographic & Accounting Features
- **Four Separate MOSE Mobile Flap-Gate Arrays Across Three Inlets:**
  1. **`mose-lido-treporti`** (`21 gates`, `420 m`, `-6.5 m` sill) feeding `Canale di Treporti -> Burano -> Torcello` and the Northern Lagoon,
  2. **`mose-lido-sannicolo`** (`20 gates`, `400 m`, `-12.0 m` sill) feeding `Bacino di San Marco -> Punta della Salute -> Canal Grande & Canale della Giudecca`,
  3. **`mose-malamocco`** (`19 gates`, `380 m`, `-14.0 m` sill) feeding `Canale dei Petroli (-14.5 m) -> Fusina / Porto Marghera` and the Central Lagoon,
  4. **`mose-chioggia`** (`18 gates`, `360 m`, `-11.0 m` sill) feeding `Chioggia Vigo & Valle Millecampi` in the Southern Lagoon.
- **Tidal-Prism Split & 2D Lagoon/Flat Storage:** Reproduces the `~365 million m³` spring tidal prism (`~42%` combined Lido, `~35%` Malamocco, `~23%` Chioggia) while excluding diked `valli da pesca` (`~92 km²`) from active tidal exchange.
- **Strict Southern Freshwater Accounting:** The mainstem **Brenta–Bacchiglione** river discharges directly to the Adriatic Sea at **Brondolo** south of Chioggia and is explicitly excluded from lagoon inflows (`unmodelled_connections` marker at Brondolo); only true `Bacino Scolante` lagoon tributaries (`Dese–Zero`, `Silone/Sile spillway`, `Marzenego/Osellino`, regulated `Naviglio del Brenta` lock/weir at `Fusina`, and `Canale dei Cuori`) enter the lagoon.
