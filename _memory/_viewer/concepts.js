(function (root) {
  "use strict";

  function activeConcepts(candidates, activeIds, minMembers = 2) {
    const active = activeIds instanceof Set ? activeIds : new Set(activeIds || []);
    const minimum = Number(minMembers);
    const rows = [];

    for (const candidate of Array.isArray(candidates) ? candidates : []) {
      const contexts = Array.isArray(candidate.contexts) ? candidate.contexts : [];
      if (contexts.length < 2 || contexts[0] === contexts[1]) continue;
      const pair = new Set(contexts.slice(0, 2));
      const evidenceById = new Map();
      for (const item of Array.isArray(candidate.evidence) ? candidate.evidence : []) {
        if (active.has(item.id) && !evidenceById.has(item.id)) evidenceById.set(item.id, item);
      }
      const evidence = [...evidenceById.values()];
      const contextsByMember = new Map();

      for (const item of evidence) {
        if (item.member == null || item.context == null || !pair.has(item.context)) continue;
        if (!contextsByMember.has(item.member)) contextsByMember.set(item.member, new Set());
        contextsByMember.get(item.member).add(item.context);
      }
      const members = [...contextsByMember]
        .filter(([, observed]) => [...pair].every(context => observed.has(context)))
        .map(([member]) => member).sort();
      if (members.length < minimum) continue;
      const qualified = new Set(members);
      let support = 0;
      const recomputedEvidence = evidence.map(item => {
        let status;
        if (item.member == null || item.context == null) status = "missing";
        else if (!pair.has(item.context)) status = "other";
        else if (!qualified.has(item.member)) status = "partial";
        else { status = "support"; support += 1; }
        return { ...item, status };
      }).sort((a, b) => a.id < b.id ? -1 : a.id > b.id ? 1 : 0);

      rows.push({ ...candidate, members, evidence: recomputedEvidence, support });
    }
    return rows;
  }

  root.activeConcepts = activeConcepts;
  if (typeof module !== "undefined" && module.exports) module.exports = activeConcepts;
})(typeof globalThis !== "undefined" ? globalThis : this);
