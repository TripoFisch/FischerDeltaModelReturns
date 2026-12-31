// Which model version a page shows (#172): node --experimental-strip-types --test src/ui/versions.test.ts
import { test } from "node:test";
import assert from "node:assert/strict";
import { stationModelLabel, deltaQuality, forecastKind, mapFolder, requireSolver, chooseVersion, kindVersion, ledgerKind, ownLayers, versionFolder, versionKey, type Versions } from "./versions.ts";

test("Delta announces only the layers in this solver run", () => {
  assert.equal(deltaQuality(["ec", "salinity"]), "Temperature and sediment unavailable");
  assert.match(deltaQuality(["ssc"]), /Temperature unavailable/);
  assert.match(deltaQuality(["temperature"]), /Sediment unavailable/);
  assert.equal(deltaQuality(["temperature", "ssc"]), "Experimental temperature and suspended sediment");
});

const two: Versions = {
  default: "dsm2",
  list: [
    { id: "dsm2", name: "DSM2", about: "DWR's model.", path: "", own: ["delta"], layers: { delta: ["flow", "ec", "temperature"] } },
    { id: "ours", name: "Our solver", about: "Ours.", path: "versions/ours/", own: ["delta"], layers: { delta: ["flow", "ec"] } },
  ],
};
const CYCLE = "https://example.org/sturgeon/data/sf-bay-delta/current";

test("a native-inflow replay has a separate ledger from the expanded river", () => {
  const entry = { ...two.list[1], ledger_kind: "live:ours-native-side" };
  const retry = { ...two, list: [two.list[0], entry] };
  assert.equal(ledgerKind(retry, "ours"), entry.ledger_kind);
  assert.equal(kindVersion(retry, entry.ledger_kind), entry);
  assert.equal(kindVersion(retry, "live:ours"), null);
});

test("the default is shown unless another is asked for or remembered", () => {
  assert.equal(chooseVersion(two, null, null).entry?.id, "dsm2");
  assert.equal(chooseVersion(two, null, "ours").entry?.id, "ours", "remembered");
  assert.equal(chooseVersion(two, "dsm2", "ours").entry?.id, "dsm2", "the address wins over the browser");
  assert.equal(chooseVersion(two, "ours", null).missing, null);
});

test("a version this cycle does not publish falls back to the default, and says which", () => {
  const one: Versions = { default: "dsm2", list: [two.list[0]] }; // ours left out this cycle
  assert.deepEqual(chooseVersion(one, null, "ours"), { entry: two.list[0], missing: "ours" });
  assert.deepEqual(chooseVersion(two, "gone", null), { entry: two.list[0], missing: "gone" });
  // An id that is not one (an odd setting, a path) is ignored, not reported.
  assert.deepEqual(chooseVersion(two, "../../x", null), { entry: two.list[0], missing: null });
  // A default that is not listed: the first listed.
  assert.equal(chooseVersion({ default: "none", list: [two.list[1]] }, null, null).entry?.id, "ours");
});

test("a cycle with one version, or none named, has no choice", () => {
  assert.deepEqual(chooseVersion(undefined, "ours", "ours"), { entry: null, missing: null });
  assert.deepEqual(chooseVersion({ default: "x", list: [] }, null, null), { entry: null, missing: null });
});

test("each version's folder is the cycle's, or the folder it names inside it", () => {
  assert.equal(versionFolder(CYCLE, null), CYCLE);
  assert.equal(versionFolder(CYCLE, two.list[0]), CYCLE);
  assert.equal(versionFolder(CYCLE, two.list[1]), `${CYCLE}/versions/ours`);
  assert.equal(versionFolder(`${CYCLE}/`, two.list[1]), `${CYCLE}/versions/ours`);
  assert.equal(versionFolder(CYCLE, { ...two.list[1], path: "../elsewhere/" }), CYCLE, "never outside the cycle");
});

test("what a version publishes itself is said reach by reach", () => {
  assert.equal(ownLayers(two.list[1]), "delta: flow, ec");
  const words: Record<string, string> = { flow_up: "flow", flow_down: "flow", area: "", ec: "saltiness", salinity: "saltiness" };
  const v = { ...two.list[1], layers: { delta: ["flow_up", "flow_down", "area", "level", "ec", "salinity"] } };
  assert.equal(ownLayers(v, (r) => (r === "delta" ? "the Delta" : r), (k) => words[k] ?? k), "the Delta: flow, level, saltiness");
});

test("the ledger keeps the default as live and another version as its own kind", () => {
  assert.equal(ledgerKind(two, "dsm2"), "live");
  assert.equal(ledgerKind(two, "ours"), "live:ours");
  assert.equal(ledgerKind(null, "anything"), "live");
  assert.equal(kindVersion(two, "live")?.id, "dsm2");
  assert.equal(kindVersion(two, "live:ours")?.id, "ours");
  assert.equal(kindVersion(two, "hindcast"), null);
  assert.equal(versionKey("rhine-meuse"), "fdmr-version-rhine-meuse");
});

test("the Delta map and primary forecast scores can only use our water", () => {
  const bay = "sf-bay-delta";
  assert.equal(mapFolder(bay), "current/versions/ours");
  assert.equal(forecastKind(bay), "live:ours");
  assert.equal(mapFolder("test-river"), "current");
  assert.equal(forecastKind("test-river"), "live");
  const reaches = [{id:"delta", flow_source:"our Saint-Venant solver beside reference run A"}];
  requireSolver(bay, {version:"ours", reaches});
  assert.throws(() => requireSolver(bay, {version:"dsm2", reaches}));
  assert.throws(() => requireSolver(bay, {version:"ours", reaches:[{id:"delta", flow_source:"dsm2 run A"}]}));
  assert.throws(() => requireSolver(bay, {reaches:[]}));
});

test("station popups describe the Delta solution loaded by the map", () => {
  const labels = {
    model_delta_solver: "Sturgeon", model_delta: "DSM2", model_bay: "Bay provider",
    model_river: "River", model_here: "Model", station_no_model: "No model",
  };
  assert.equal(stationModelLabel("sf-bay-delta", "delta", labels), "Sturgeon");
  assert.equal(stationModelLabel("reference", "delta", labels), "DSM2");
  assert.equal(stationModelLabel("sf-bay-delta", "bay", labels), "Bay provider");
  assert.equal(stationModelLabel("sf-bay-delta", "river", labels), "River");
  assert.equal(stationModelLabel("sf-bay-delta", "another", labels), "Model");
  assert.equal(stationModelLabel("sf-bay-delta", undefined, labels), "No model");
});
