"""Validated loading and reconstruction for Holographic Semantic Memory."""
from __future__ import annotations

import re
import string
from pathlib import Path
from typing import Any

import yaml

TOKEN_ID = re.compile(r"^tk_[a-z][a-z0-9_]*$")
PATTERN_ID = re.compile(r"^pt_[a-z][a-z0-9_]*$")


class _UniqueKeyLoader(yaml.SafeLoader):
    pass


def _mapping_without_duplicates(loader, node, deep=False):
    mapping = {}
    for key_node, value_node in node.value:
        key = loader.construct_object(key_node, deep=deep)
        if not isinstance(key, str):
            raise ValueError("YAML keys must be strings")
        if key in mapping:
            raise ValueError(f"duplicate YAML key: {key}")
        mapping[key] = loader.construct_object(value_node, deep=deep)
    return mapping


_UniqueKeyLoader.add_constructor(yaml.resolver.BaseResolver.DEFAULT_MAPPING_TAG, _mapping_without_duplicates)


def _frontmatter(path: Path) -> dict[str, Any]:
    try:
        content = path.read_text(encoding="utf-8")
    except OSError as exc:
        raise ValueError(f"Cannot read {path}: {exc}") from exc
    if not content.startswith("---\n"):
        raise ValueError(f"{path}: missing YAML frontmatter")
    closing = re.search(r"^---[ \t]*$", content[4:], re.MULTILINE)
    if closing is None:
        raise ValueError(f"{path}: unterminated YAML frontmatter")
    try:
        data = yaml.load(content[4:4 + closing.start()], Loader=_UniqueKeyLoader)
    except (yaml.YAMLError, ValueError) as exc:
        raise ValueError(f"{path}: invalid YAML: {exc}") from exc
    if not isinstance(data, dict):
        raise ValueError(f"{path}: frontmatter must be a mapping")
    return data


def _paths(root_dir: str | Path, kind: str, item_id: str) -> list[Path]:
    base = Path(root_dir) / "_memory"
    return [base / "_agent" / kind / f"{item_id}.md", base / "_system" / kind / f"{item_id}.md"]


def _find(root_dir: str | Path, kind: str, item_id: str) -> Path:
    for path in _paths(root_dir, kind, item_id):  # agent definitions intentionally override system ones
        if path.is_file():
            return path
    raise ValueError(f"Unknown {kind[:-1]} id: {item_id}")


def _token(root_dir: str | Path, token_id: str) -> dict[str, Any]:
    if not isinstance(token_id, str) or not TOKEN_ID.fullmatch(token_id):
        raise ValueError(f"Invalid token id: {token_id!r}")
    path = _find(root_dir, "tokens", token_id)
    data = _frontmatter(path)
    if data.get("id") != token_id or data.get("type") != "semantic_token":
        raise ValueError(f"{path}: id/type must match {token_id!r}/'semantic_token'")
    if not isinstance(data.get("is_base"), bool):
        raise ValueError(f"{path}: is_base must be a boolean")
    decomposes = data.get("decomposes_to", [])
    is_a = data.get("is_a", [])
    associated = data.get("associated_with", [])
    if not isinstance(decomposes, list) or not all(isinstance(x, str) and TOKEN_ID.fullmatch(x) for x in decomposes):
        raise ValueError(f"{path}: decomposes_to must be a list of token ids")
    if data["is_base"] and decomposes:
        raise ValueError(f"{path}: base token cannot decompose")
    if not data["is_base"] and not decomposes:
        raise ValueError(f"{path}: composite token needs decomposes_to components")
    if not isinstance(is_a, list) or not all(isinstance(x, str) and TOKEN_ID.fullmatch(x) for x in is_a):
        raise ValueError(f"{path}: is_a must be a list of token ids")
    if not isinstance(associated, list):
        raise ValueError(f"{path}: associated_with must be a list")
    for relation in associated:
        if (not isinstance(relation, dict) or set(relation) != {"token", "weight"}
                or not isinstance(relation["token"], str) or not TOKEN_ID.fullmatch(relation["token"])
                or isinstance(relation["weight"], bool) or not isinstance(relation["weight"], (int, float))
                or not 0 <= relation["weight"] <= 1):
            raise ValueError(f"{path}: associated_with entries require token and weight in [0, 1]")
    data["decomposes_to"], data["is_a"], data["associated_with"] = decomposes, is_a, associated
    return data


def load_token(token_id: str, root_dir: str | Path = ".") -> dict[str, Any]:
    """Load a token and validate all of its direct references."""
    data = _token(root_dir, token_id)
    for ref in data["decomposes_to"] + data["is_a"] + [x["token"] for x in data["associated_with"]]:
        _token(root_dir, ref)
    return data


def _pattern(root_dir: str | Path, pattern_id: str) -> dict[str, Any]:
    if not isinstance(pattern_id, str) or not PATTERN_ID.fullmatch(pattern_id):
        raise ValueError(f"Invalid pattern id: {pattern_id!r}")
    path = _find(root_dir, "patterns", pattern_id)
    data = _frontmatter(path)
    if data.get("id") != pattern_id or not isinstance(data.get("type"), str):
        raise ValueError(f"{path}: invalid id/type")
    slots = data.get("slots")
    if not isinstance(slots, list) or not isinstance(data.get("template"), str):
        raise ValueError(f"{path}: slots and template are required")
    names = []
    for slot in slots:
        if not isinstance(slot, dict) or not isinstance(slot.get("name"), str) or not slot["name"].isidentifier():
            raise ValueError(f"{path}: each slot needs a valid name")
        if slot["name"] in names or not isinstance(slot.get("requires_token"), str):
            raise ValueError(f"{path}: duplicate slot or missing requires_token")
        names.append(slot["name"])
        load_token(slot["requires_token"], root_dir)
        if "optional" in slot and not isinstance(slot["optional"], bool):
            raise ValueError(f"{path}: optional must be boolean")
    try:
        parsed = list(string.Formatter().parse(data["template"]))
        if any(field == "" or spec or conversion for _, field, spec, conversion in parsed):
            raise ValueError("only named, plain template fields are supported")
        fields = [field for _, field, _, _ in parsed if field is not None]
    except ValueError as exc:
        raise ValueError(f"{path}: invalid template: {exc}") from exc
    if set(fields) != set(names):
        raise ValueError(f"{path}: template fields must exactly match slot names")
    return data


def _is_a(token_id: str, required: str, root_dir: str | Path) -> bool:
    pending, seen = [token_id], set()
    while pending:
        current = pending.pop()
        if current == required:
            return True
        if current in seen:
            continue
        seen.add(current)
        pending.extend(load_token(current, root_dir)["is_a"])
    return False


def _decomposition(token_id: str, root_dir: str | Path, active: set[str] | None = None) -> list[str]:
    active = set() if active is None else active
    if token_id in active:
        raise ValueError(f"decomposes_to cycle includes {token_id}")
    active.add(token_id)
    data = load_token(token_id, root_dir)
    result = [token_id] if data["is_base"] else [leaf for child in data["decomposes_to"] for leaf in _decomposition(child, root_dir, active)]
    active.remove(token_id)
    return list(dict.fromkeys(result))


def validate_catalog(root_dir: str | Path = ".") -> None:
    """Raise ValueError if any system or agent token/pattern is invalid."""
    base = Path(root_dir) / "_memory"
    if not (base / "_system" / "tokens").is_dir():
        raise ValueError(f"Missing token catalog at {base / '_system' / 'tokens'}")
    for scope in ("_system", "_agent"):
        for path in (base / scope / "tokens").glob("*.md"):
            token_id = path.stem
            load_token(token_id, root_dir)
            _decomposition(token_id, root_dir)
            def visit(current: str, active: set[str], done: set[str]) -> None:
                if current in active:
                    raise ValueError(f"is_a cycle includes {current}")
                if current in done:
                    return
                active.add(current)
                for parent in load_token(current, root_dir)["is_a"]:
                    visit(parent, active, done)
                active.remove(current)
                done.add(current)
            visit(token_id, set(), set())
        for path in (base / scope / "patterns").glob("*.md"):
            _pattern(root_dir, path.stem)


def reconstruct_memory(pattern_id: str, slot_fillings: dict[str, str], root_dir: str | Path = ".") -> tuple[str, dict[str, str]]:
    pattern = _pattern(root_dir, pattern_id)
    if not isinstance(slot_fillings, dict):
        raise ValueError("slot_fillings must be a mapping")
    known = {slot["name"] for slot in pattern["slots"]}
    extra = set(slot_fillings) - known
    if extra:
        raise ValueError(f"Unknown slots: {', '.join(sorted(extra))}")
    values = {}
    for slot in pattern["slots"]:
        name, provided = slot["name"], slot_fillings.get(slot["name"])
        if provided is None:
            if slot.get("optional", False):
                values[name] = ""
                continue
            raise ValueError(f"Missing required slot: {name}")
        load_token(provided, root_dir)
        required = slot["requires_token"]
        if not _is_a(provided, required, root_dir):
            raise ValueError(f"Token {provided!r} does not satisfy requirement {required!r}")
        label = provided[3:].replace("_", " ").upper()
        values[name] = (label + " ") if slot.get("prefix_space") else label
    return pattern["template"].format(**values).strip(), values


if __name__ == "__main__":
    import sys
    if sys.platform == "win32":
        sys.stdout.reconfigure(encoding="utf-8")
    fillings = {"subject": "tk_frog", "descriptor_1": "tk_green", "action": "tk_sitting", "location": "tk_pond"}
    memory_text, _ = reconstruct_memory("pt_event_01", fillings)
    print("🧠 RECONSTRUCTED MEMORY:")
    print(memory_text)
