"""Time based strength and explicit reinforcement for episodic memories."""

from __future__ import annotations

from datetime import date, datetime, timezone
import json
import os
from pathlib import Path
import uuid

from .._tools.instances import load_instances


_FLOOR = 1e-8


def _utc_date(value: str | date | datetime) -> date:
    if isinstance(value, datetime):
        parsed = value
    elif isinstance(value, date):
        return value
    elif isinstance(value, str):
        try:
            parsed = datetime.fromisoformat(value.replace("Z", "+00:00"))
        except ValueError as exc:
            raise ValueError("date must be an ISO date or timestamp") from exc
    else:
        raise ValueError("date must be an ISO date or timestamp")
    if parsed.tzinfo is None:
        parsed = parsed.replace(tzinfo=timezone.utc)
    return parsed.astimezone(timezone.utc).date()


def _as_of(value: str | date | datetime | None) -> date:
    return _utc_date(value) if value is not None else datetime.now(timezone.utc).date()


def _reinforcement_events(root_dir: str | Path) -> dict[tuple[str, str], list[date]]:
    directory = Path(root_dir) / "_memory" / "_agent" / "reinforcements"
    events: dict[tuple[str, str], list[date]] = {}
    if not directory.is_dir():
        return events
    for path in directory.glob("*.json"):
        try:
            event = json.loads(path.read_text(encoding="utf-8"))
            required = ("memory_id", "created_at", "timestamp")
            if not isinstance(event, dict) or not all(
                isinstance(event.get(k), str) and event[k].strip() for k in required
            ):
                raise ValueError("expected memory_id, created_at and timestamp strings")
            key = (event["memory_id"], event["created_at"])
            _utc_date(event["created_at"])
            events.setdefault(key, []).append(_utc_date(event["timestamp"]))
        except ValueError as exc:
            raise ValueError(f"Invalid reinforcement event in {path.name}: {exc}") from exc
    return events


def state_for(records: list[dict], root_dir: str | Path = ".", as_of: str | date | datetime | None = None) -> dict:
    """Return pre-consolidation strength state keyed by memory ID."""
    today = _as_of(as_of)
    persisted_events = _reinforcement_events(root_dir)
    result = {}
    for record in records:
        metadata = record["metadata"]
        created = metadata["timestamp"]
        created_day = _utc_date(created)
        age = max(0, (today - created_day).days)
        importance = float(metadata["importance"])
        half_life = 30.0 * (0.5 + importance)
        events = sorted(day for day in persisted_events.get((record["id"], created), [])
                        if created_day <= day <= today)
        # Existing strength decays between events; each explicit event adds
        # amplitude to the current value, capped at three.
        amplitude = 1.0
        last_day = created_day
        for event_day in events:
            amplitude *= 2.0 ** (-(event_day - last_day).days / half_life)
            amplitude = min(3.0, amplitude + 0.5)
            last_day = event_day
        strength = amplitude * 2.0 ** (-max(0, (today - last_day).days) / half_life)
        result[record["id"]] = {
            "strength": max(_FLOOR, float(strength)),
            "halfLife": half_life,
            "age": age,
            "boosts": len(events),
        }
    return result


def reinforce(memory_id: str, root_dir: str | Path = ".", as_of: str | date | datetime | None = None) -> Path:
    """Record one explicit, immutable reinforcement event for an instance."""
    today = datetime.now(timezone.utc).date()
    event_day = _as_of(as_of)
    if event_day > today:
        raise ValueError("reinforcement date cannot be in the future")
    records = load_instances(root_dir)
    record = next((item for item in records if item["id"] == memory_id), None)
    if record is None:
        raise ValueError(f"Unknown memory ID: {memory_id}")
    created = record["metadata"]["timestamp"]
    if event_day < _utc_date(created):
        raise ValueError("reinforcement date cannot be before memory creation")
    directory = Path(root_dir) / "_memory" / "_agent" / "reinforcements"
    directory.mkdir(parents=True, exist_ok=True)
    path = directory / f"{memory_id}_{uuid.uuid4().hex}.json"
    payload = {
        "memory_id": memory_id,
        "created_at": created,
        "timestamp": datetime.combine(event_day, datetime.min.time(), timezone.utc).isoformat().replace("+00:00", "Z"),
    }
    # Exclusive creation prevents overwriting even in the unlikely event of a collision.
    with path.open("x", encoding="utf-8", newline="\n") as handle:
        handle.write(json.dumps(payload, sort_keys=True) + "\n")
        handle.flush()
        os.fsync(handle.fileno())
    return path
