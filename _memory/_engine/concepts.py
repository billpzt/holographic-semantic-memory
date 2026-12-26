"""Mine repeated literal co-occurrence relations from memory records."""

from __future__ import annotations

from collections import defaultdict
import hashlib
import json
from typing import Any, Iterable, Mapping


def discover(records: Iterable[Mapping[str, Any]], min_members: int = 2) -> list[dict[str, Any]]:
    """Find member tokens seen with both sides of a context-token pair.

    Only the supplied records' literal slots are considered. A unique record ID
    contributes at most once, and conflicting definitions for one ID are rejected.
    """
    if isinstance(min_members, bool) or not isinstance(min_members, int) or min_members < 2:
        raise ValueError("min_members must be an integer of at least 2")

    canonical: dict[str, tuple[str, dict[str, str]]] = {}
    for record in records:
        if not isinstance(record, Mapping):
            raise ValueError("each record must be a mapping")
        memory_id, pattern, slots = record.get("id"), record.get("source_pattern"), record.get("slots")
        if not isinstance(memory_id, str) or not memory_id or not isinstance(pattern, str) or not pattern:
            raise ValueError("each record must have non-empty string id and source_pattern")
        if not isinstance(slots, Mapping) or any(
            not isinstance(role, str) or not role or not isinstance(token, str) or not token
            for role, token in slots.items()
        ):
            raise ValueError("each record must have non-empty string slot roles and tokens")
        definition = (pattern, dict(sorted(slots.items())))
        if memory_id in canonical and canonical[memory_id] != definition:
            raise ValueError(f"conflicting duplicate record id: {memory_id}")
        canonical[memory_id] = definition

    # Index observed (pattern, member role, context role, member, context) pairs.
    observed: dict[tuple[str, str, str, str], set[str]] = defaultdict(set)
    pattern_ids: dict[str, list[str]] = defaultdict(list)
    for memory_id, (pattern, slots) in canonical.items():
        pattern_ids[pattern].append(memory_id)
        for member_role, member in slots.items():
            for context_role, context in slots.items():
                if member_role != context_role:
                    observed[(pattern, member_role, context_role, member)].add(context)

    # Build candidates directly from each member's observed contexts. This avoids
    # comparing every member/context index entry against every other entry.
    pair_members: dict[tuple[str, str, str, str, str], set[str]] = defaultdict(set)
    for (pattern, member_role, context_role, member), context_values in observed.items():
        values = sorted(context_values)
        for index, left in enumerate(values):
            for right in values[index + 1:]:
                pair_members[(pattern, member_role, context_role, left, right)].add(member)

    results: list[dict[str, Any]] = []
    for (pattern, member_role, context_role, left, right), member_set in sorted(pair_members.items()):
        contexts = (left, right)
        members = sorted(member_set)
        if len(members) < min_members:
            continue
        key = [pattern, member_role, context_role, list(contexts)]
        ident = "tk_learned_" + hashlib.sha256(
            json.dumps(key, separators=(",", ":"), ensure_ascii=False).encode("utf-8")
        ).hexdigest()[:16]
        evidence = []
        for memory_id in sorted(pattern_ids[pattern]):
            slots = canonical[memory_id][1]
            member_value, context_value = slots.get(member_role), slots.get(context_role)
            if member_value is None or context_value is None:
                status = "missing"
            elif context_value not in contexts:
                status = "other"
            elif set(contexts).issubset(observed[(pattern, member_role, context_role, member_value)]):
                status = "support"
            else:
                status = "partial"
            evidence.append({"id": memory_id, "member": member_value,
                             "context": context_value, "status": status})
        results.append({"id": ident, "pattern": pattern, "member_role": member_role,
                        "context_role": context_role, "contexts": list(contexts),
                        "members": members, "support": sum(e["status"] == "support" for e in evidence),
                        "evidence": evidence})
    return sorted(results, key=lambda item: (item["pattern"], item["member_role"],
                                             item["context_role"], item["contexts"], item["id"]))
