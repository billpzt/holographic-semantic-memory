"""Consolidate repeated literal slot pairs into auditable memory groups."""

from __future__ import annotations

from collections import defaultdict
from itertools import combinations
from typing import Any, Iterable, Mapping


def consolidate(records: Iterable[Mapping[str, Any]], min_support: int = 2) -> list[dict[str, Any]]:
    """Find repeated pairs of literal role/token facts within each pattern.

    Pair support is the set of distinct memory IDs containing both exact
    role/token slots. Pairs with the same support set are combined into one
    group, preserving all observed shared slots.
    """
    if isinstance(min_support, bool) or not isinstance(min_support, int) or min_support < 1:
        raise ValueError("min_support must be a positive integer")

    # pattern -> pair -> IDs. Building fresh normalized values keeps inputs untouched.
    pair_ids: dict[str, dict[tuple[tuple[str, str], tuple[str, str]], set[str]]] = defaultdict(lambda: defaultdict(set))
    for record in records:
        if not isinstance(record, Mapping):
            raise ValueError("each record must be a mapping")
        memory_id = record.get("id")
        pattern = record.get("source_pattern")
        slots = record.get("slots")
        if not isinstance(memory_id, str) or not memory_id:
            raise ValueError("each record must have a non-empty string id")
        if not isinstance(pattern, str) or not pattern:
            raise ValueError("each record must have a non-empty source_pattern")
        if not isinstance(slots, Mapping):
            raise ValueError("each record must have a slots mapping")
        if any(not isinstance(role, str) or not role or not isinstance(token, str) or not token
               for role, token in slots.items()):
            raise ValueError("slot roles and tokens must be non-empty strings")
        facts = sorted(slots.items())
        for pair in combinations(facts, 2):
            pair_ids[pattern][pair].add(memory_id)

    result: list[dict[str, Any]] = []
    for pattern in sorted(pair_ids):
        # Invert pair support, then merge all pairs whose distinct-ID support is identical.
        by_support: dict[frozenset[str], set[tuple[str, str]]] = defaultdict(set)
        for pair, ids in pair_ids[pattern].items():
            if len(ids) >= min_support:
                by_support[frozenset(ids)].update(pair)
        for support_ids, slot_facts in by_support.items():
            result.append({
                "pattern": pattern,
                "slots": dict(sorted(slot_facts)),
                "ids": sorted(support_ids),
                "support": len(support_ids),
            })
    return sorted(result, key=lambda group: (group["pattern"], tuple(group["ids"]), tuple(group["slots"].items())))


def factors(groups: Iterable[Mapping[str, Any]]) -> dict[str, float]:
    """Return a single nonstacking 1.25 factor for every supported memory ID."""
    supported: set[str] = set()
    for group in groups:
        if not isinstance(group, Mapping):
            raise ValueError("each group must be a mapping")
        ids = group.get("ids")
        if not isinstance(ids, (list, tuple, set, frozenset)):
            raise ValueError("each group must have an ids collection")
        supported.update(memory_id for memory_id in ids if isinstance(memory_id, str) and memory_id)
    return {memory_id: 1.25 for memory_id in sorted(supported)}
