import {readFileSync} from "node:fs";
import {DisplayWater} from "../../../ui/src/ui/displayWater.ts";
const [xy,synthetic]=JSON.parse(readFileSync(0,"utf8"));
const src=synthetic??JSON.parse(readFileSync("regions/"+process.argv[2]+"/display_water.json","utf8"));
const water=new DisplayWater(src);
console.log(JSON.stringify(xy.map(p=>water.contains(p))));
