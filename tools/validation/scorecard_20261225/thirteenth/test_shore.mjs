import {test} from 'node:test';
import assert from 'node:assert/strict';
import {solve} from '../ninth/momentum.mjs';

const base = {
  nx:3,ny:2,dx:80,dy:80,dt:1,dtout:6,drag:0.0025,river:0,
  open:[3,4,5],north:[],probes:[0,1,2],active:Array(6).fill(true),
  sea:[0,0.2,0],battery:[0,0,0],tx:[0,0,0],ty:[0,0,0],discharge:[0,0,0],
  depth:Array(6).fill(2),terrain:Array(6).fill([-2]),ridges:Array(7).fill([-2])
};

test('uniform levels recover the original solver exactly',()=>{
  const section=base.sea.map(h=>Array(3).fill(h));
  assert.deepEqual(solve({...base,section}),solve(base));
});
test('a cross-shore gradient is conservative and reverses symmetrically',()=>{
  const s=[[0,0,0],[0.3,0.2,0.1],[0.12,0,-0.12]];
  const a=solve({...base,section:s});
  const b=solve({...base,section:s.map(r=>r.slice().reverse())});
  assert.ok(a.closure<1e-12 && a.lost===0 && a.peakCourant<1);
  assert.ok(a.result[1][0]>a.result[1][2]);
  for(let i=0;i<3;i++) assert.ok(Math.abs(a.result[2][i]-b.result[2][2-i])<1e-12);
});
test('reject invalid open boundary samples',()=>{
  for(const section of [[],[[0],[1],[2]],[[0,0,0],[0,NaN,0],[0,0,0]]]){
    assert.throws(()=>solve({...base,section}),/Invalid water levels/);
  }
});
