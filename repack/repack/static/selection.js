"use strict";
// Pure selection helpers, shared by the browser and dependency-free Node tests.
(function (root) {
  function questionNames(scopes, groups) {
    return [...new Set(scopes.flatMap(step => groups[step.name] || []))];
  }
  function selectQuestions(session, names, selected, preserveExisting = false) {
    for (const text of new Set(names)) {
      const question = session.questions.find(q => q.text === text);
      if (question) {
        if (!preserveExisting) question.selected = selected;
      } else if (selected) session.questions.push({text, answer: "", selected: true});
    }
  }
  function addScope(session, name, groups) {
    session.scopes.push({name, instruction: "", pause: false});
    selectQuestions(session, groups[name] || [], true, true);
  }
  function setOutputs(session, names, selected) {
    const values = new Set(session.outputs);
    for (const name of names) selected ? values.add(name) : values.delete(name);
    session.outputs = [...values];
  }
  function assetKey(asset) {
    return JSON.stringify([asset.repo, asset.commit, asset.path]);
  }
  function setAssets(session, assets, selected) {
    const values = new Map(session.assets.map(a => [assetKey(a), a]));
    for (const asset of assets) {
      const key = assetKey(asset);
      if (selected) { if (!values.has(key)) values.set(key, asset); }
      else values.delete(key);
    }
    session.assets = [...values.values()];
  }
  const api = {questionNames, selectQuestions, addScope, setOutputs, assetKey, setAssets};
  if (typeof module !== "undefined" && module.exports) module.exports = api;
  else root.RepackSelection = api;
})(globalThis);
