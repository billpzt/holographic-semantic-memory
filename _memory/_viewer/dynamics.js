(function (root) {
  "use strict";

  function simulateDynamics(data, activeIds, day, boosts, consolidated) {
    const active = activeIds instanceof Set ? activeIds : new Set(activeIds || []);
    const events = Array.isArray(boosts) ? boosts : [];
    const weights = {};
    const records = (data.records || []).filter(record => active.has(record.id));

    for (const record of records) {
      const life = record.life || {};
      const strength = Number(life.strength);
      const halfLife = Number(life.halfLife);
      let weight = strength;
      const applicable = events.filter(event => event.id === record.id && event.day >= 0 && event.day <= day)
        .sort((a, b) => a.day - b.day);
      let cursor = 0;
      for (const event of applicable) {
        weight *= Math.pow(2, -(event.day - cursor) / halfLife);
        weight = Math.min(3, weight + 0.5);
        cursor = event.day;
      }
      weight *= Math.pow(2, -(day - cursor) / halfLife);
      weights[record.id] = Math.max(1e-8, weight);
    }

    const pairs = new Map();
    const byPattern = new Map();
    for (const record of records) {
      if (!byPattern.has(record.pattern)) byPattern.set(record.pattern, []);
      byPattern.get(record.pattern).push(record);
    }
    for (const [pattern, rows] of byPattern) {
      const supports = new Map();
      for (const record of rows) {
        const facts = Object.entries(record.slots || {}).sort(([a], [b]) => a.localeCompare(b));
        for (let i = 0; i < facts.length; i++) for (let j = i + 1; j < facts.length; j++) {
          const pair = JSON.stringify([facts[i], facts[j]]);
          if (!supports.has(pair)) supports.set(pair, new Set());
          supports.get(pair).add(record.id);
        }
      }
      const bySupport = new Map();
      for (const [pair, ids] of supports) if (ids.size >= 2) {
        const sortedIds = [...ids].sort();
        const key = sortedIds.join("\u0000");
        if (!bySupport.has(key)) bySupport.set(key, { pattern, ids: sortedIds, slots: {} });
        for (const [role, value] of JSON.parse(pair)) bySupport.get(key).slots[role] = value;
      }
      for (const [key, group] of bySupport) pairs.set(pattern + "\u0001" + key, group);
    }
    const groups = [...pairs.values()].map(group => ({
      pattern: group.pattern,
      slots: Object.fromEntries(Object.entries(group.slots).sort(([a], [b]) => a.localeCompare(b))),
      ids: group.ids,
      support: group.ids.length
    })).sort((a, b) => a.pattern.localeCompare(b.pattern) || a.ids.join("\u0000").localeCompare(b.ids.join("\u0000")) || JSON.stringify(a.slots).localeCompare(JSON.stringify(b.slots)));

    if (consolidated) {
      const supported = new Set(groups.flatMap(group => group.ids));
      for (const id of supported) weights[id] = Math.max(1e-8, weights[id] * 1.25);
    }
    return { weights, groups };
  }

  root.simulateDynamics = simulateDynamics;
  if (typeof module !== "undefined" && module.exports) module.exports = simulateDynamics;
})(typeof globalThis !== "undefined" ? globalThis : this);
