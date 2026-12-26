(function (root) {
  "use strict";

  function activeAbstractions(candidates, activeIds, minSupport = 2) {
    const active = activeIds instanceof Set ? activeIds : new Set(activeIds || []);
    const minimum = Number(minSupport);
    const rows = [];

    for (const candidate of Array.isArray(candidates) ? candidates : []) {
      const evidenceById = new Map();
      for (const evidence of Array.isArray(candidate.evidence) ? candidate.evidence : []) {
        if (active.has(evidence.id) && !evidenceById.has(evidence.id)) {
          evidenceById.set(evidence.id, evidence);
        }
      }
      const evidence = [...evidenceById.values()];
      const supporting = evidence.filter(item => item.status === "support");
      const observed = evidence.filter(item => item.status !== "missing");
      const support = supporting.length;
      const category = candidate.category;
      const supportingTokens = new Set();

      for (const item of supporting) {
        const path = Array.isArray(item.path) ? item.path : [];
        const categoryIndex = path.indexOf(category);
        if (typeof item.token === "string" && item.token !== category &&
            categoryIndex > 0 && path.slice(0, categoryIndex).includes(item.token)) {
          supportingTokens.add(item.token);
        }
      }

      if (support < minimum || supportingTokens.size < 2) continue;
      rows.push({
        ...candidate,
        evidence,
        support,
        observed: observed.length,
        coverage: observed.length ? support / observed.length : 0,
      });
    }

    return rows.sort((a, b) => b.support - a.support || b.coverage - a.coverage ||
      (a.id < b.id ? -1 : a.id > b.id ? 1 : 0));
  }

  root.activeAbstractions = activeAbstractions;
  if (typeof module !== "undefined" && module.exports) module.exports = activeAbstractions;
})(typeof globalThis !== "undefined" ? globalThis : this);
