import stations from "./stations.json" with { type: "json" };
import assert from "node:assert/strict";
import test from "node:test";
import { levelChecks, measuredRows, nextDay, regionScore, cm, activeLeads } from "./scorecard.ts";
import type { Forecasts, Row } from "./data";

const archive = {
  region: "ny-harbor", generated:Date.parse("2026-12-26T06:00Z")/1000, window_days:30, columns:[], rows:[],
  points: [{site:"a",name:"Flow",reach:"river",source:"usgs",parameter:"discharge"},
           {site:"b",name:"Runoff",reach:"river",source:"ispra",parameter:"discharge"},
           {site:"c",name:"Temperature",reach:"bay",source:"noaa-tides",parameter:"water_temperature"}],
} satisfies Forecasts;
const record: Row = {point:0,kind:"live",issue_day:"2026-12-23",target_day:"2026-12-24",lead_days:1,n:24,
  rmse:1,persistence_rmse:2,persistence_n:24,skill_vs_persistence:0.5,bias:0,crmse:1,correlation:null,nse:null,willmott:null};

test("empty and unmeasured comparisons produce no rows or artificial zero error",()=>{
  assert.deepEqual(nextDay(archive,[]),[]);
  assert.deepEqual(measuredRows(archive,[
    {...record,point:1},{...record,point:77},{...record,rmse:null},{...record,n:0},
  ]),[]);
  assert.equal(cm(0),"0.0 cm");
  assert.equal(cm(undefined),"N/A");
  assert.equal(regionScore({release:"2.1.0",regions:[]},stations.sscofs,"2.1.1"),null);
});

test("daily summary separates units, source, date and availability",()=>{
  const summary=nextDay(archive,[record,
    {...record,kind:"hindcast"},{...record,kind:"live:ours"},{...record,lead_days:2},
    {...record,point:1},{...record,issue_day:"2026-12-25",target_day:"2026-12-26"},
    {...record,issue_day:"2026-12-24",target_day:"2026-12-25",rmse:3,persistence_n:20},
    {...record,point:2,rmse:2}
  ]);
  assert.deepEqual(summary,[
    {parameter:"discharge",count:2,days:2,stations:1,names:["Flow"],heldFlow:false,error:2,compared:1,wins:1,ties:0},
    {parameter:"water_temperature",count:1,days:1,stations:1,names:["Temperature"],heldFlow:false,error:2,compared:1,wins:0,ties:1}
  ]);
});

test("do not double count gauges, or score model inputs as independent checks",()=>{
  const a={site:"8761927",level_readings:1400,level_rmse_m:0.149};
  const region=Object.entries(stations.inputs).find(([,sites])=>sites.includes("8761305"))![0];
  const run={region,reaches:[{station_checks:[{site:a.site},a,a,{...a,site:"8761305"}]}]};
  const checks=levelChecks(run,region);
  assert.equal(checks.length,2);
  assert.equal(checks[0].input,false);
  assert.equal(checks[1].input,true);
  assert.equal(cm(checks[0].error),"14.9 cm");
  assert.deepEqual(levelChecks(run,"humboldt-bay"),[]);
  for(const [id,site] of [["humboldt-bay","9418767"],["venice-lagoon","LIDO_DIGA_SUD"]]){
    assert.ok(levelChecks({region:id,reaches:[{station_checks:[{...a,site}]}]},id)[0].input);
  }
});

test("model comparisons require both centered errors on the matching station record",()=>{
  const check={site:"9439040",level_readings:1680,level_rmse_m:.2,
    SSCOFS:{readings:1606,rmse_tide_m:.12,ours_rmse_tide_m:.09}};
  const second={...check,site:"9440569",SSCOFS:{...check.SSCOFS,readings:80}};
  const rows=levelChecks({region:stations.sscofs,reaches:[{station_checks:[check,second]}]},stations.sscofs);
  assert.equal(rows[0].comparison?.ours_rmse_tide_m,.09);
  assert.equal(rows[1].comparison,null);
});

test("identify the scored tributary and only its declared last-reading policy",()=>{
  const run={region:archive.region,reaches:[{assumptions:[
    {input:"usgs a discharge (main)",how:"held at its last value"},
  ]}]};
  const result=nextDay(archive,[record],run)[0];
  assert.equal(result.heldFlow,true);
  assert.deepEqual(result.names,["Flow"]);
  assert.equal(nextDay(archive,[record],{...run,region:"other"})[0].heldFlow,false);
  const two={...archive,points:[...archive.points,{...archive.points[0],site:"d",name:"Creek"}]};
  const both=nextDay(two,[record,{...record,point:3}],run)[0];
  assert.equal(both.heldFlow,false);
  assert.deepEqual(both.names,["Creek","Flow"]);
});

test("Puget outlook drops expired hours and rejects future issues or wrong datums", () => {
  const issued = "2026-12-25T20:00Z";
  const f = {issued, datum:"NAVD", stations:[], valid:[21,22,23].map(h=>"2026-12-25T"+h+":00Z")};
  const now = Date.parse(issued);
  assert.deepEqual(activeLeads(f,now+3600000).map(h=>h.i),[1,2]);
  assert.deepEqual(activeLeads(f,now-1),[]);
  assert.deepEqual(activeLeads({...f,datum:"MSL"},now),[]);
  assert.deepEqual(activeLeads({...f,valid:[f.valid[2]]},now),[]);
  assert.deepEqual(activeLeads(f,now+10800000),[]);
});
