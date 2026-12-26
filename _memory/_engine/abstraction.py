"""Derive typed, auditable abstractions from repeated slot contexts."""

from __future__ import annotations

from collections import defaultdict, deque
from functools import lru_cache
import hashlib
import json
from typing import Any, Callable, Iterable, Mapping


GENERIC_CATEGORIES = frozenset({
    "tk_entity", "tk_location", "tk_action", "tk_attribute", "tk_living_being",
})


def derive(records: Iterable[Mapping[str, Any]], read_token: Callable[[str], Mapping[str, Any]],
           min_support: int = 2) -> list[dict[str, Any]]:
    """Find same-pattern literal-context predictions of typed target classes."""
    if isinstance(min_support, bool) or not isinstance(min_support, int) or min_support < 2:
        raise ValueError("min_support must be an integer of at least 2")

    @lru_cache(None)
    def paths_from(token: str) -> dict[str, list[str]]:
        """Shortest is_a paths, with deterministic resolution of equal lengths."""
        paths = {token: [token]}
        queue = deque([token])
        while queue:
            current = queue.popleft()
            for parent in sorted(read_token(current).get("is_a", [])):
                if parent not in paths:
                    paths[parent] = paths[current] + [parent]
                    queue.append(parent)
        return paths

    # One canonical record per ID and pattern prevents duplicate rows inflating support.
    groups: dict[tuple[str, str, str], dict[str, dict[str, str]]] = defaultdict(dict)
    for record in records:
        if not isinstance(record, Mapping):
            raise ValueError("each record must be a mapping")
        memory_id, pattern, slots = record.get("id"), record.get("source_pattern"), record.get("slots")
        if not isinstance(memory_id, str) or not memory_id or not isinstance(pattern, str) or not pattern:
            raise ValueError("each record must have non-empty string id and source_pattern")
        if not isinstance(slots, Mapping) or any(not isinstance(r, str) or not r or not isinstance(t, str) or not t for r, t in slots.items()):
            raise ValueError("each record must have non-empty string slot roles and tokens")
        normalized = dict(sorted(slots.items()))
        for context_role, context_token in normalized.items():
            groups[(pattern, context_role, context_token)].setdefault(memory_id, normalized)

    result: list[dict[str, Any]] = []
    for (pattern, context_role, context_token), by_id in sorted(groups.items()):
        target_roles = sorted({role for slots in by_id.values() for role in slots if role != context_role})
        for target_role in target_roles:
            present = {mid: slots[target_role] for mid, slots in by_id.items() if target_role in slots}
            if len(present) < min_support or len(set(present.values())) < 2:
                continue
            categories = {ancestor for token in set(present.values())
                          for ancestor in paths_from(token) if ancestor != token}
            for category in sorted(categories - GENERIC_CATEGORIES):
                paths = {mid: paths_from(token).get(category) for mid, token in present.items()}
                support_ids = sorted(mid for mid, path in paths.items() if path is not None)
                strict_tokens = {present[mid] for mid in support_ids if present[mid] != category}
                if len(support_ids) < min_support or len(strict_tokens) < 2:
                    continue
                evidence = []
                for mid in sorted(by_id):
                    token = by_id[mid].get(target_role)
                    path = paths.get(mid) if token is not None else None
                    status = "missing" if token is None else ("support" if path is not None else "other")
                    evidence.append({"id": mid, "status": status, "token": token,
                                     "path": path if path is not None else []})
                key = [pattern, context_role, context_token, target_role, category]
                ident = "abs_" + hashlib.sha256(json.dumps(key, separators=(",", ":"), ensure_ascii=False).encode()).hexdigest()[:16]
                result.append({"id": ident, "pattern": pattern, "context_role": context_role,
                               "context_token": context_token, "target_role": target_role,
                               "category": category, "support": len(support_ids),
                               "observed": len(present),
                               "coverage": len(support_ids) / len(present), "evidence": evidence})
    return sorted(result, key=lambda item: (item["pattern"], item["context_role"], item["context_token"],
                                            item["target_role"], item["category"], item["id"]))
