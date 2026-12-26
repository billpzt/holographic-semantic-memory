"""On-demand semantic hypotheses, kept separate from episodic memory."""
from functools import lru_cache

from .._engine.abstraction import derive
from .instances import load_instances
from .reconstruct import load_token, validate_catalog


def report(root_dir=".", min_support=2, token=None):
    """Include the original roles and source details for local audit."""
    validate_catalog(root_dir)
    rows = load_instances(root_dir)
    records = {r["id"]: r for r in rows}
    read = lru_cache(None)(lambda key: load_token(key, root_dir))
    if token is not None:
        read(token)
    rules = derive(rows, read, min_support=min_support)
    result = []
    for rule in rules:
        if token is not None and token not in (rule["context_token"], rule["category"]):
            continue
        for item in rule["evidence"]:
            row = records[item["id"]]
            item.update(slots=row["slots"], text=row["text"], source=row["metadata"]["source"],
                        timestamp=row["metadata"]["timestamp"])
        result.append(rule)
    return result
