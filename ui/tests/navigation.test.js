import assert from "node:assert/strict";
import { readFileSync } from "node:fs";
import test from "node:test";
import { transpileModule, ModuleKind } from "typescript";

const source = readFileSync(new URL("../src/ui/navigation.ts", import.meta.url), "utf8");
const js = transpileModule(source, { compilerOptions: { module: ModuleKind.ES2022 } }).outputText;
const { regionAtRoot } = await import(`data:text/javascript;base64,${Buffer.from(js).toString("base64")}`);
const ids = ["sf-bay-delta", "rhine-meuse", "columbia"];

test("editor, results and help keep the deployment region with directory and explicit index URLs", () => {
  for (const region of ids) for (const page of ["editor", "validation", "help"]) for (const leaf of ["", "index.html"]) {
    const route = region === "sf-bay-delta" ? "bay-delta" : region;
    const location = new URL(`https://tripofisch.com/sturgeon/${route}/${page}/${leaf}`);
    const root = new URL("../", location).href;
    assert.equal(regionAtRoot(ids, root, null), region);
  }
});

test("explicit region overrides deployment; empty query infers region; local preview defaults", () => {
  const root = "https://tripofisch.com/sturgeon/rhine-meuse/";
  assert.equal(regionAtRoot(ids, root, "columbia"), "columbia");
  assert.equal(regionAtRoot(ids, root, ""), "rhine-meuse");
  assert.equal(regionAtRoot(ids, "http://localhost:5173/", null), "sf-bay-delta");
});
