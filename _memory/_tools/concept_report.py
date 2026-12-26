"""Auditable reports and private proposal snapshots for learned concepts."""

from __future__ import annotations

from pathlib import Path
import re
from typing import Any

import yaml

from .._engine.concepts import discover
from .._engine.evaluation import evaluate
from .instances import load_instances
from .reconstruct import validate_catalog


_CONCEPT_ID = re.compile(r"^tk_learned_[0-9a-f]{16}$")


def _label(candidate: dict[str, Any]) -> str:
    members = ", ".join(token.removeprefix("tk_").replace("_", " ") for token in candidate["members"])
    contexts = " and ".join(token.removeprefix("tk_").replace("_", " ") for token in candidate["contexts"])
    member_role = candidate["member_role"].replace("_", " ")
    context_role = candidate["context_role"].replace("_", " ")
    return f"{members} ({member_role}) across {contexts} ({context_role})"


def report(root_dir: str | Path = ".", min_members: int = 2, token: str | None = None) -> list[dict[str, Any]]:
    """Discover repeated literal relations and attach their validated provenance."""
    validate_catalog(root_dir)
    rows = load_instances(root_dir)
    by_id = {row["id"]: row for row in rows}
    if type(min_members) is not int or min_members < 2:
        raise ValueError("min_members must be an integer of at least 2")
    candidates = discover(rows)
    evaluations = evaluate(candidates)
    if token is not None and not isinstance(token, str):
        raise ValueError("token must be a string or None")

    result = []
    for candidate in candidates:
        if len(candidate["members"]) < min_members:
            continue
        if token is not None and token not in {
            candidate["id"], *candidate["members"], *candidate["contexts"]
        }:
            continue
        enriched = dict(candidate, evaluation=evaluations[candidate["id"]])
        evidence = []
        for item in candidate["evidence"]:
            row = by_id[item["id"]]
            evidence.append({
                **item,
                "slots": row["slots"],
                "source": row["metadata"]["source"],
                "timestamp": row["metadata"]["timestamp"],
                "text": row["text"],
            })
        enriched["evidence"] = evidence
        enriched["label"] = _label(candidate)
        enriched["kind"] = "proposed_concept"
        result.append(enriched)
    return result


def save_proposal(concept_id: str, root_dir: str | Path = ".") -> Path:
    """Exclusively save a freshly derived concept proposal under private memory."""
    if not isinstance(concept_id, str) or not _CONCEPT_ID.fullmatch(concept_id):
        raise ValueError("concept_id must be a tk_learned_ ID with 16 lowercase hex digits")
    matches = [item for item in report(root_dir) if item["id"] == concept_id]
    if not matches:
        raise ValueError(f"No currently derived concept matches {concept_id}")
    proposal = matches[0]
    directory = Path(root_dir) / "_memory" / "_agent" / "proposals"
    directory.mkdir(parents=True, exist_ok=True)
    path = directory / f"{concept_id}.md"
    frontmatter = yaml.safe_dump(
        {"id": concept_id, "kind": "proposed_concept", "proposal": proposal},
        sort_keys=False,
        allow_unicode=True,
    )
    explanation = (
        f"# {proposal['label']}\n\n"
        f"This is a proposed concept derived from {proposal['support']} supporting "
        f"instances. It groups the listed member tokens because each was observed "
        f"with both listed context tokens in the same named roles of "
        f"`{proposal['pattern']}`. Review the evidence before treating the proposal "
        "as a shared semantic definition.\n"
    )
    try:
        with path.open("x", encoding="utf-8", newline="\n") as handle:
            handle.write("---\n" + frontmatter + "---\n" + explanation)
    except FileExistsError as exc:
        raise FileExistsError(f"Proposal already exists; refusing to overwrite: {path}") from exc
    return path
