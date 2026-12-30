# Offline floodplain renderer

Use the same WebAssembly and hydraulic control fixture as [the wetting study](../new_hope_20261230/replay.md), retaining both NumPy volume arrays and pulse.json in WEB. Start with the repository Python environment, Playwright and a local Chromium headless shell named by SHELL_BIN. OUT is an empty private working directory. Run these from the repository root with installed UI dependencies.

```sh
V=tools/validation/delta_inundation_view_20261230
export SOURCE="$PWD/$V/draw.mjs"
export OUT
(cd ui && node --input-type=module <<'JS'
import {build} from 'vite';
await build({configFile:false,publicDir:false,logLevel:'error',build:{emptyOutDir:false,outDir:process.env.OUT,
  lib:{entry:process.env.SOURCE,formats:['es'],fileName:()=> 'draw.js'}}});
JS
)
python "$V/check.py" "$OUT" "$WEB"
```

The browser draws the real viewer canvas under a fixed north-up camera. All network requests are intercepted. A deliberately empty permanent-water mask tests temporary storage on normally dry ground. The tracer has a known position and must remain present. Compare counts to frames.json. Antialiasing can change pixel counts between browser builds. Fixed example temperature, sediment and salinity values exercise the colour path, while stored volumes come from the two hydraulic controls. The test makes no claim about background map tiles, the public site or tracer forecast accuracy.
