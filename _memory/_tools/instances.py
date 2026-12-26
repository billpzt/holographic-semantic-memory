"""Persist named pattern instances as validated YAML-frontmatter Markdown."""

from __future__ import annotations

from datetime import datetime, timezone
from pathlib import Path
import re
from typing import Any

import yaml

from _memory._tools.reconstruct import reconstruct_memory, _frontmatter, _pattern


_ID_RE = re.compile(r"^mem_[A-Za-z0-9][A-Za-z0-9_-]*$")
_TOKEN_RE = re.compile(r"^tk_[A-Za-z0-9][A-Za-z0-9_-]*$")
_METADATA_DEFAULTS = {"source": "unknown", "confidence": 1.0, "importance": 0.5}


def _instance_dir(root_dir: str | Path) -> Path:
    return Path(root_dir) / "_memory" / "_agent" / "instances"


def _validated_slots(pattern_id: str, slots: Any, root_dir: str | Path) -> dict[str, str]:
    if not isinstance(slots, dict):
        raise ValueError("slots must be a mapping of pattern slot names to token IDs")
    pattern = _pattern(root_dir, pattern_id)
    declared = [entry.get("name") for entry in pattern.get("slots", []) if isinstance(entry, dict)]
    if not declared or any(not isinstance(name, str) for name in declared):
        raise ValueError(f"Pattern {pattern_id} has no valid named slots")
    extra = set(slots) - set(declared)
    if extra:
        raise ValueError(f"Unknown slot names for pattern: {sorted(extra)}")
    result: dict[str, str] = {}
    for name in declared:
        if name not in slots:
            continue
        token = slots[name]
        if not isinstance(token, str) or not _TOKEN_RE.fullmatch(token):
            raise ValueError(f"Invalid token ID for slot {name!r}: {token!r}")
        result[name] = token
    return result


def _validated_metadata(metadata: dict[str, Any] | None) -> dict[str, Any]:
    if metadata is not None and not isinstance(metadata, dict):
        raise ValueError("metadata must be a mapping")
    result = dict(_METADATA_DEFAULTS)
    result["timestamp"] = datetime.now(timezone.utc).isoformat(timespec="seconds").replace("+00:00", "Z")
    result.update(metadata or {})
    if not isinstance(result.get("timestamp"), str) or not result["timestamp"].strip():
        raise ValueError("metadata.timestamp must be a non-empty string")
    try:
        datetime.fromisoformat(result["timestamp"].removesuffix("Z"))
    except ValueError as exc:
        raise ValueError("metadata.timestamp must use ISO format") from exc
    if not isinstance(result.get("source"), str) or not result["source"].strip():
        raise ValueError("metadata.source must be a non-empty string")
    for key in ("confidence", "importance"):
        value = result.get(key)
        if isinstance(value, bool) or not isinstance(value, (int, float)) or not 0 <= value <= 1:
            raise ValueError(f"metadata.{key} must be a number from 0 to 1")
    return result


def save_instance(
    memory_id: str,
    pattern_id: str,
    slots: dict[str, str],
    root_dir: str | Path = ".",
    metadata: dict[str, Any] | None = None,
) -> dict[str, Any]:
    """Render and exclusively create a memory instance Markdown file."""
    if not isinstance(memory_id, str) or not _ID_RE.fullmatch(memory_id):
        raise ValueError("memory_id must be a safe ID matching mem_[A-Za-z0-9][A-Za-z0-9_-]*")
    named_slots = _validated_slots(pattern_id, slots, root_dir)
    info = _validated_metadata(metadata)
    text, _ = reconstruct_memory(pattern_id, named_slots, root_dir)
    directory = _instance_dir(root_dir)
    directory.mkdir(parents=True, exist_ok=True)
    path = directory / f"{memory_id}.md"
    document = "---\n" + yaml.safe_dump(
        {"id": memory_id, "source_pattern": pattern_id, "slots": named_slots, "metadata": info},
        sort_keys=False, allow_unicode=True,
    ) + "---\n# Reconstructed Memory\n" + text + "\n"
    try:
        with path.open("x", encoding="utf-8", newline="\n") as handle:
            handle.write(document)
    except FileExistsError as exc:
        raise FileExistsError(f"Instance already exists; refusing to overwrite: {path}") from exc
    return {"id": memory_id, "source_pattern": pattern_id, "slots": named_slots, "metadata": info, "text": text}


def _legacy_slots(data: dict[str, Any], pattern_id: str, root_dir: str | Path, path: Path) -> dict[str, str]:
    tokens = data.get("tokens_used")
    if isinstance(tokens, dict):
        return _validated_slots(pattern_id, tokens, root_dir)
    if isinstance(tokens, list):
        raise ValueError(
            f"Ambiguous legacy tokens_used in {path.name}: flat token lists do not identify named slots; "
            "migrate by replacing tokens_used with a slots mapping"
        )
    raise ValueError(f"Instance {path.name} has neither named slots nor valid tokens_used")


def load_instances(root_dir: str | Path = ".") -> list[dict[str, Any]]:
    """Load and re-render all instance Markdown files in stable ID order."""
    directory = _instance_dir(root_dir)
    if not directory.exists():
        return []
    results: list[dict[str, Any]] = []
    for path in sorted(directory.glob("*.md")):
        data = _frontmatter(path)
        memory_id = data.get("id", path.stem)
        if not isinstance(memory_id, str) or not _ID_RE.fullmatch(memory_id) or path.stem != memory_id:
            raise ValueError(f"Invalid or mismatched instance ID in {path.name}")
        pattern_id = data.get("source_pattern")
        if not isinstance(pattern_id, str):
            raise ValueError(f"Missing source_pattern in {path.name}")
        if "slots" in data:
            slots = _validated_slots(pattern_id, data["slots"], root_dir)
        else:
            slots = _legacy_slots(data, pattern_id, root_dir, path)
        metadata = data.get("metadata")
        if metadata is None:
            metadata = {key: data[key] for key in ("timestamp", "source", "confidence", "importance") if key in data}
        if not isinstance(metadata, dict):
            raise ValueError(f"metadata must be a mapping in {path.name}")
        if "timestamp" not in metadata or "source" not in metadata or "confidence" not in metadata or "importance" not in metadata:
            raise ValueError(f"metadata in {path.name} must include timestamp, source, confidence, and importance")
        # Validate without synthesizing a timestamp during reads.
        timestamp = metadata["timestamp"]
        if isinstance(timestamp, datetime):
            timestamp = timestamp.isoformat().replace("+00:00", "Z")
            metadata["timestamp"] = timestamp
        metadata = _validated_metadata(metadata)
        text, _ = reconstruct_memory(pattern_id, slots, root_dir)
        results.append({"id": memory_id, "source_pattern": pattern_id, "slots": slots, "metadata": metadata, "text": text})
    return results
