"use strict";
const assert = require("node:assert/strict");
const {test} = require("node:test");
const S = require("../repack/static/selection.js");
const fresh = () => ({scopes:[],questions:[],outputs:[],assets:[]});

test("scope addition selects complete group once and honors explicit deselection", () => {
  const session = fresh(), groups = {Design:["Shared","Design-specific"],Critique:["Shared","Risk"]};
  S.addScope(session,"Design",groups);
  assert.deepEqual(session.questions.map(q=>q.text),["Shared","Design-specific"]);
  session.questions[0].answer="keep";
  S.selectQuestions(session,["Shared"],false);
  S.addScope(session,"Critique",groups);
  assert.deepEqual(S.questionNames(session.scopes,groups),["Shared","Design-specific","Risk"]);
  assert.equal(session.questions.length,3);
  assert.equal(session.questions[0].selected,false);
  S.selectQuestions(session,["Shared","Risk"],true);
  assert.equal(session.questions[0].answer,"keep");
  assert.equal(session.questions[0].selected,true);
  S.addScope(session,"Design",groups);
  assert.equal(session.scopes.length,3);
  assert.equal(session.questions.length,3);
});
test("output multi-selection adds/removes batches without duplicates",()=>{
  const s=fresh();
  S.setOutputs(s,["Code","Review"],true);
  S.setOutputs(s,["Review","Plan"],true);
  assert.deepEqual(s.outputs,["Code","Review","Plan"]);
  S.setOutputs(s,["Review","Plan"],false);
  assert.deepEqual(s.outputs,["Code"]);
});
test("asset bulk selection preserves other branches and chosen mode",()=>{
  const s=fresh(), a={repo:"r",commit:"a",path:"a.md",mode:"inline"}, b={repo:"r",commit:"b",path:"a.md",mode:"reference"}, c={repo:"r",commit:"a",path:"c.md",mode:"reference"};
  S.setAssets(s,[a],true);
  S.setAssets(s,[{...a,mode:"reference"},b,c],true);
  assert.equal(s.assets.length,3);
  assert.equal(s.assets[0].mode,"inline");
  S.setAssets(s,[a,c],false);
  assert.deepEqual(s.assets,[b]);
});
