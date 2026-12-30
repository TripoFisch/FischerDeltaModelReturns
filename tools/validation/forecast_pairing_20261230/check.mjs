import { pathToFileURL } from "node:url";
import { resolve } from "node:path";
import { readFileSync } from "node:fs";

const root = resolve(process.argv[2] ?? ".");
const path = (file) => resolve(root, file);
const base = "ui/src/ui/review";
const api = await import(pathToFileURL(path(base + "/data.ts")));
const words = JSON.parse(readFileSync(path("text/en.json"), "utf8"));
const row = {kind:"live", point:0, issue_day:"2001-01-01", target_day:"2001-01-02",
  lead_days:1, n:24, rmse:2, bias:0, source_n:24, source_rmse:4, skill_vs_source:0.5,
  persistence_n:24, persistence_rmse:1, skill_vs_persistence:-1};
const other = {...row, point:1, rmse:100, source_n:0, source_rmse:null, skill_vs_source:null,
  persistence_n:0, persistence_rmse:null, skill_vs_persistence:null};
const partial = {...row, source_n:6, rmse:20};
const show = (rows, metric) => {
  const c = [...api.cells(rows,metric).values()][0];
  const l = api.byLead(rows,metric)[0];
  return {value:c.value, stations:c.points, pairs:c.pairs, model:c.model_rmse,
    baseline:"baseline_rmse" in c ? c.baseline_rmse : c.persistence_rmse,
    leadModel:l.model_rmse,leadBaseline:l.baseline_rmse};
};
const result = {
  sourceLabel: words.review_bar_source,
  source:show([row],"skill_vs_source"),
  held:show([row],"skill_vs_persistence"),
  withGap:show([row,other],"skill_vs_source"),
  partial:show([partial],"skill_vs_source"),
  raw:show([row,other],"rmse"),
  unavailable:show([other],"skill_vs_source"),
  tide:show([{...other,kind:"tidal"}],"rmse"),
  zero:show([{...row,source_rmse:0,skill_vs_source:null}],"skill_vs_source"),
};
console.log(JSON.stringify(result,null,2));
