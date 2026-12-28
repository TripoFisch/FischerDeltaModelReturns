import { defineConfig, type Plugin } from "vite";
import { svelte } from "@sveltejs/vite-plugin-svelte";
import { readdirSync, readFileSync, statSync } from "node:fs";
import { relative, resolve } from "node:path";
import { regionalPages } from "./discovery.mjs";

// The regions' own settings files (regions/<id>/**/*.toml), served at
// region-data/<id>/..., so the model editor can write a "propose as a change"
// patch against the very text it changes (#131). Settings only, no code.
const REGIONS = resolve(import.meta.dirname, "../regions");
function tomls(dir: string): string[] {
  return readdirSync(dir).flatMap((n) => {
    const p = resolve(dir, n);
    return statSync(p).isDirectory() ? tomls(p) : n.endsWith(".toml") ? [p] : [];
  });
}
const regionData: Plugin = {
  name: "fdmr-region-data",
  configureServer(server) {
    server.middlewares.use("/region-data/", (req, res, next) => {
      const f = resolve(REGIONS, decodeURIComponent((req.url ?? "").split("?")[0].replace(/^\//, "")));
      if (!f.startsWith(REGIONS) || !f.endsWith(".toml")) return next();
      try {
        res.setHeader("Content-Type", "text/plain; charset=utf-8");
        res.end(readFileSync(f));
      } catch {
        next();
      }
    });
  },
  generateBundle() {
    for (const f of tomls(REGIONS)) {
      this.emitFile({ type: "asset", fileName: `region-data/${relative(REGIONS, f).replaceAll("\\", "/")}`, source: readFileSync(f) });
    }
  },
};

// Served under /sturgeon/ (specification section 9.3).
export default defineConfig({
  base: "./",
  plugins: [svelte(), regionData, {
    name: "sturgeon-regional-html",
    apply: "build",
    writeBundle(options) {
      if (!options.dir) throw Error("Regional discovery needs a build directory");
      regionalPages(options.dir);
    },
  }],
  worker: { format: "es" },
  // On-screen words live in /text, outside this folder (specification 4.2).
  server: { fs: { allow: [".."] } },
  build: {
    target: "es2022",
    outDir: "dist",
    emptyOutDir: true,
    // The map, each region's own review page and model editor (#131), and its help on settings.
    rollupOptions: {
      input: {
        main: resolve(import.meta.dirname, "index.html"),
        validation: resolve(import.meta.dirname, "validation/index.html"),
        editor: resolve(import.meta.dirname, "editor/index.html"),
        help: resolve(import.meta.dirname, "help/index.html"),
      },
    },
  },
});
