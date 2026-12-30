// Exercise the production map and editor hooks in an offline browser.
import { addPoolWater } from "../../../ui/src/ui/map";
import { features } from "../../../ui/src/ui/editor/model";
import { partShape } from "../../../ui/src/ui/editor/parts";

export function run(pools) {
  const shell = [[0, 0], [12, 0], [12, 12], [0, 12], [0, 0]];
  const hole = [[4, 4], [4, 8], [8, 8], [8, 4], [4, 4]];
  const pond = [[14, 0], [18, 0], [18, 4], [14, 4], [14, 0]];
  const g = { nodes: [], lines: [], pools: [...pools,
    { id: "check", polygons: [[shell, hole], [pond]] },
    { id: "partial", outline: [shell.slice(0, -1)] },
    { id: "untyped", outline: [shell, hole] },
    { id: "legacy", outline: [pond] },
  ].map(p => ({ ...p, nodes: [], lon: 3, lat: 3 })) };
  let drawn;
  const map = {
    once: (_, callback) => callback(),
    getSource: () => null,
    getLayer: () => null,
    addLayer: () => {},
    addSource: (_, src) => { drawn = src.data.features; },
  };
  addPoolWater(map, "test", g);
  const edit = features("test", "reach", "network", g).filter(f => f.geometry.type === "MultiPolygon");
  const geo = drawn.map(f => f.geometry);
  const names = drawn.map(f => f.properties.id);
  const selected = names.map(id => partShape({ type: "pool", id, reach: "reach" }, [{ id: "reach", g }], []));
  if (JSON.stringify(geo) !== JSON.stringify(edit.map(f => f.geometry)) ||
      JSON.stringify(geo) !== JSON.stringify(selected)) throw new Error("different geometry in the editor");
  const ctx = document.createElement("canvas").getContext("2d");
  for (const poly of geo[names.indexOf("check")].coordinates) {
    ctx.beginPath();
    for (const [first, ...rest] of poly) {
      ctx.moveTo(...first);
      for (const p of rest) ctx.lineTo(...p);
      ctx.closePath();
    }
    ctx.fill();
  }
  return { names, alpha: [[2,2], [6,6], [13,2], [16,2]].map(p => ctx.getImageData(...p, 1, 1).data[3]) };
}
