// Local viewer audit only: current source/UI, read-only published data/tiles.
// node tests/serve-review.mjs https://tripofisch.com/sturgeon/bay-delta
// Generated ui/src/compute/pkg and npm dependencies must already be present.
import { createServer } from "vite";
import { fileURLToPath } from "node:url";

const target = process.argv[2];
if (!target || new URL(target).protocol !== "https:") throw new Error("Supply the HTTPS viewer root that publishes data and basemap folders");
const readOnly = {
  name: "read-only-audit-proxy",
  configureServer(server) {
    server.middlewares.use((req, res, next) => {
      if (req.method !== "GET" && req.method !== "HEAD") {
        res.statusCode = 405;
        res.end("This audit server permits reads only.");
      } else next();
    });
  },
};
const server = await createServer({
  root: fileURLToPath(new URL("..", import.meta.url)),
  plugins: [readOnly],
  server: {
    host: "127.0.0.1", port: 5178, strictPort: true,
    proxy: Object.fromEntries(["/data", "/basemap"].map((p) => [p, { target, changeOrigin: true }])),
  },
});
await server.listen();
server.printUrls();
