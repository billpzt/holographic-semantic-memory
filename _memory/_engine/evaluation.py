"""Evaluate mined co-occurrence proposals using their supplied evidence."""

from __future__ import annotations

from collections import Counter, defaultdict
from itertools import combinations
from math import comb
from typing import Any, Iterable, Mapping


def _hypergeometric_tail(population: int, left_size: int, right_size: int,
                         overlap: int) -> float:
    """Probability of at least ``overlap`` shared items in two uniform sets."""
    if population <= 0:
        return 1.0
    denominator = comb(population, right_size)
    low = max(overlap, 0, left_size + right_size - population)
    high = min(left_size, right_size)
    if low > high:
        return 0.0
    return sum(comb(left_size, x) * comb(population - left_size, right_size - x)
               for x in range(low, high + 1)) / denominator


def evaluate(candidates: Iterable[Mapping[str, Any]]) -> dict[str, dict[str, Any]]:
    """Score candidates from :func:`concepts.discover` and return rows by ID."""
    items = list(candidates)
    by_id = {item["id"]: item for item in items}
    if len(by_id) != len(items):
        raise ValueError("candidate IDs must be unique")

    # Population and context incidence are scoped to the same mining stratum.
    strata: dict[tuple[str, str, str], dict[str, Any]] = {}
    for item in items:
        key = (item["pattern"], item["member_role"], item["context_role"])
        state = strata.setdefault(key, {"members": set(), "contexts": defaultdict(set)})
        for row in item.get("evidence", []):
            member, context = row.get("member"), row.get("context")
            if member is not None and context is not None:
                state["members"].add(member)
                state["contexts"][context].add(member)

    result: dict[str, dict[str, Any]] = {}
    for item in items:
        ident = item["id"]
        members = set(item["members"])
        state = strata[(item["pattern"], item["member_role"], item["context_role"])]
        population = len(state["members"])
        novelty = 1 - len(members) / population if population else 0.0

        peers = [other for other in items if other["id"] != ident
                 and (other["pattern"], other["member_role"], other["context_role"])
                 == (item["pattern"], item["member_role"], item["context_role"])]
        similarities = []
        for other in peers:
            peer_members = set(other["members"])
            union = members | peer_members
            similarities.append((len(members & peer_members) / len(union) if union else 0.0,
                                 other["id"]))
        redundancy = max((score for score, _ in similarities), default=0.0)
        nearest = (min(other_id for score, other_id in similarities if score == redundancy)
                   if redundancy > 0 else None)

        first, second = item["contexts"]
        left = state["contexts"].get(first, set())
        right = state["contexts"].get(second, set())
        p = _hypergeometric_tail(population, len(left), len(right), len(left & right))
        context_count = len(state["contexts"])
        tests = comb(context_count, 2)
        adjusted = min(1.0, p * tests)

        support_rows = [row for row in item.get("evidence", []) if row.get("status") == "support"]
        counts = Counter((row.get("member"), row.get("context")) for row in support_rows)
        recovered = sum(counts[(row.get("member"), row.get("context"))] > 1
                        for row in support_rows)
        support = len(support_rows)
        predictive = recovered / support if support else 0.0

        if redundancy >= 0.8:
            decision = "review"
        elif adjusted <= 0.05 + 1e-12 and predictive >= 0.5 and novelty >= 0.2 - 1e-12:
            decision = "retain"
        else:
            decision = "monitor"
        reasons = [key for key, passed in (
            ("redundancy", redundancy < 0.8), ("adjusted", adjusted <= 0.05 + 1e-12),
            ("predictive", predictive >= 0.5), ("novelty", novelty >= 0.2 - 1e-12),
        ) if not passed]
        result[ident] = {"novelty": novelty, "redundancy": redundancy, "nearest": nearest,
                         "p": p, "adjusted": adjusted, "tests": tests,
                         "population": population, "predictive": predictive,
                         "recovered": recovered, "decision": decision, "reasons": reasons}
    return result
