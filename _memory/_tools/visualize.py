"""Export validated HSM records and phase vectors into the browser viewer."""

from __future__ import annotations

from datetime import datetime, timezone
from _memory._engine.dynamics import state_for
from _memory._engine.abstraction import derive
from _memory._engine.concepts import discover
from functools import lru_cache
import json
import shutil
import tempfile
from pathlib import Path
from typing import Any

from _memory._engine.fourier import phase
from _memory._engine.index import features_for
from _memory._tools.instances import load_instances
from _memory._tools.reconstruct import load_token, reconstruct_memory, validate_catalog


_DEMO_SLOTS = (
    ("mem_demo_frog_pond", "pt_event_01", {
        "subject": "tk_frog", "descriptor_1": "tk_green",
        "action": "tk_sitting", "location": "tk_pond",
    }),
    ("mem_demo_fire_mountain", "pt_causal_01", {
        "cause_entity": "tk_fire", "cause_action": "tk_spreading",
        "effect_entity": "tk_mountain", "effect_action": "tk_erupting",
    }),
    ("mem_demo_amphibian", "pt_identity_01", {
        "entity": "tk_frog", "primary_descriptor": "tk_green", "category": "tk_amphibian",
    }),
    ("mem_demo_pond", "pt_event_01", {
        "subject": "tk_frog", "action": "tk_sitting", "location": "tk_pond",
    }),
    ("mem_demo_lake", "pt_event_01", {
        "subject": "tk_frog", "action": "tk_swimming", "location": "tk_lake",
    }),
    ("mem_demo_forest", "pt_event_01", {
        "subject": "tk_frog", "action": "tk_sitting", "location": "tk_forest",
    }),
    ("mem_demo_duck_lake", "pt_event_01", {
        "subject": "tk_duck", "action": "tk_sitting", "location": "tk_lake",
    }),
    ("mem_demo_duck_pond", "pt_event_01", {
        "subject": "tk_duck", "action": "tk_swimming", "location": "tk_pond",
    }),
    ("mem_demo_eruption_fire", "pt_causal_01", {
        "cause_entity": "tk_mountain", "cause_action": "tk_erupting",
        "effect_entity": "tk_fire", "effect_action": "tk_spreading",
    }),
)


def _interleaved(vector) -> list[float]:
    """Flatten complex values as [real, imag, ...], preserving float precision."""
    result: list[float] = []
    for value in vector:
        result.extend((float(value.real), float(value.imag)))
    return result


def _demo_records(root_dir: str | Path) -> list[dict[str, Any]]:
    rows = []
    importance = [0.8, 0.1, 0.5, 0.2, 0.7, 0.4, 0.6, 0.3, 0.9]
    for i, (memory_id, pattern_id, slots) in enumerate(_DEMO_SLOTS):
        text, _ = reconstruct_memory(pattern_id, slots, root_dir)
        rows.append({"id": memory_id, "text": text, "slots": dict(slots),
                     "source_pattern": pattern_id,
                     "metadata": {"timestamp": "2026-01-01T00:00:00Z", "importance": importance[i]}})
    return rows


def export_html(path: str | Path, root_dir: str | Path = ".", dimensions: int = 4096,
                demo: bool = False) -> Path:
    """Exclusively create a self-contained viewer HTML file from a memory catalog."""
    # phase() owns the canonical dimensions validation; do it even for empty catalogs.
    phase("hsm:dimension-check", dimensions)
    if not isinstance(demo, bool):
        raise ValueError("demo must be a boolean")

    if demo:
        # Never include private agent overrides in a shareable example.
        with tempfile.TemporaryDirectory() as temp:
            shutil.copytree(Path(__file__).resolve().parents[1] / "_system",
                            Path(temp) / "_memory/_system")
            return _render(path, temp, dimensions, True)
    return _render(path, root_dir, dimensions, False)


def _render(path, root_dir, dimensions, demo):
    validate_catalog(root_dir)
    records = _demo_records(root_dir) if demo else load_instances(root_dir)
    if not records:
        raise ValueError("No memory instances found; add records or export with --demo")

    read_token = lru_cache(None)(lambda token_id: load_token(token_id, root_dir))
    day = "2026-01-01" if demo else datetime.now(timezone.utc).date().isoformat()
    states = state_for(records, root_dir, day)
    payload_records = []
    cue_labels: set[str] = set()
    for row in records:
        features = features_for(row["slots"], read_token)
        cue_labels.update(features)
        payload_records.append({
            "id": row["id"],
            "text": row["text"],
            "slots": row["slots"],
            "pattern": row["source_pattern"],
            "life": states[row["id"]],
            "features": features,
            "vector": _interleaved(phase(f"event:{row['id']}", dimensions)),
        })

    payload = {
        "dimensions": dimensions,
        "demo": demo,
        "records": payload_records,
        "abstractions": derive(records, read_token),
        "concepts": discover(records),
        "cues": {label: _interleaved(phase(label, dimensions)) for label in sorted(cue_labels)},
    }
    data_json = json.dumps(payload, ensure_ascii=False, separators=(",", ":")).replace("<", "\\u003c")

    root = Path(__file__).resolve().parents[2]
    template_path = root / "_memory" / "_viewer" / "index.html"
    field_path = root / "_memory" / "_viewer" / "field.js"
    app_path = root / "_memory" / "_viewer" / "app.js"
    template = template_path.read_text(encoding="utf-8")
    field_js = field_path.read_text(encoding="utf-8")
    dynamics_js = (app_path.parent / "dynamics.js").read_text(encoding="utf-8")
    app_js = "\n".join([dynamics_js,
                        (app_path.parent / "concepts.js").read_text(encoding="utf-8"),
                        (app_path.parent / "evaluation.js").read_text(encoding="utf-8"),
                        (app_path.parent / "formation.js").read_text(encoding="utf-8"),
                        (app_path.parent / "abstraction.js").read_text(encoding="utf-8"),
                        (app_path.parent / "evidence.js").read_text(encoding="utf-8"),
                        app_path.read_text(encoding="utf-8")])
    if template.count("__HSM_DATA__") != 1 or template.count("/*__HSM_JS__*/") != 1:
        raise ValueError(f"Viewer template must contain exactly one data and JavaScript placeholder: {template_path}")
    rendered = template.replace("/*__HSM_JS__*/", field_js + "\n" + app_js).replace("__HSM_DATA__", data_json)
    output = Path(path)
    with output.open("x", encoding="utf-8", newline="\n") as handle:
        handle.write(rendered)
    return output
