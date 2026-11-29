import { defineConfig } from "vite";
import { svelte } from "@sveltejs/vite-plugin-svelte";
import { resolve } from "node:path";

// Served under /sturgeon/ (specification section 9.3).
export default defineConfig({
  base: "./",
  plugins: [svelte()],
  worker: { format: "es" },
  // On-screen words live in /text, outside this folder (specification 4.2).
  server: { fs: { allow: [".."] } },
  build: {
    target: "es2022",
    outDir: "dist",
    emptyOutDir: true,
    // The map, and each region's own review page and model editor (#131).
    rollupOptions: {
      input: {
        main: resolve(__dirname, "index.html"),
        review: resolve(__dirname, "review.html"),
        editor: resolve(__dirname, "editor.html"),
      },
    },
  },
});
