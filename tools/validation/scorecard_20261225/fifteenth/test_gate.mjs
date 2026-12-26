import test from 'node:test';
import assert from 'node:assert/strict';
import {advanceGate} from './tidegate.mjs';
test('move in two six-minute increments and bracket by fixed states',()=>{
  let opening=1;
  const history=[.7,.81,1,2,.8,.4].map(h=>opening=advanceGate(opening,h,'stage'));
  assert.deepEqual(history,[1,.5,0,0,.5,1]);
  assert.equal(advanceGate(1,0,'shut'),0);
  assert.equal(advanceGate(0,3,'free'),1);
  assert.throws(()=>advanceGate(1,0,'unknown'));
});
