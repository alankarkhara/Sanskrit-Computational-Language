"use strict";
const assert = require("node:assert/strict");
require("../docs/simulator/fixtures.js");
const {nextKey} = require("../docs/simulator/simulator.js");
const data = globalThis.SCL_RC4_DATA;
for (const track of data.tracks) {
  const {states} = track;
  const visited = new Set();
  function visit(key) {
    assert.ok(!visited.has(key),"cycle");
    visited.add(key);
    const state = states[key];
    assert.ok(state.native);
    assert.equal(nextKey(states,key,"constructor"),null);
    assert.equal(nextKey(states,key,"toString"),null);
    assert.equal(nextKey(states,key,"__proto__"),null);
    if (!state.question) {
      for (const option of ["share_only","all_steps","scheduled","success","noteA","noteB"])
        assert.equal(nextKey(states,key,option),null);
      return;
    }
    for (const option of state.question.options) {
      const child = nextKey(states,key,option.value);
      assert.ok(Object.hasOwn(states,child));
      visit(child);
    }
  }
  visit("start");
  assert.equal(visited.size,5);
  assert.equal(visited.size,Object.keys(states).length);
  assert.equal(nextKey(states,"start","noteA"),null);
  assert.equal(states.all_steps.native.status,"revise_time_conflict");
}
console.log("PASS: exact choices and all 10 states; invalid, stale, and terminal transitions rejected.");
