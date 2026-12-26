"""Rebuildable index over validated Markdown records. Scores are not probabilities."""
from collections import deque
import hashlib
import json
import os
import tempfile
import zipfile
from functools import lru_cache
from pathlib import Path

import numpy as np

from .fourier import Field
from .dynamics import state_for
from .consolidation import consolidate, factors
from .._tools.instances import load_instances
from .._tools.reconstruct import load_token, validate_catalog


def features_for(slots, read_token):
    """Only expand stored facts. Querying a frog needn't match every living being."""
    features = {}

    def include(role, token, weight):
        for label in (f"role:{role}={token}", f"token:{token}"):
            features[label] = max(weight, features.get(label, 0.0))

    for role, token in slots.items():
        include(role, token, 1.0)
        data = read_token(token)
        for link in data.get("associated_with", []):
            include(role, link["token"], link["weight"])
        # A shared ancestor counts once, even with multiple inheritance.
        pending = deque([(token, 1.0)])
        seen = set()
        while pending:
            current, strength = pending.popleft()
            if current in seen:
                continue
            seen.add(current)
            info = read_token(current)
            for child in [*info.get("is_a", []), *info.get("decomposes_to", [])]:
                include(role, child, strength * 0.6)
                pending.append((child, strength * 0.6))
    return features


def get_field(root, records, read_token, dimensions, rebuild=False):
    rows = []
    for row in records:
        cues = features_for(row["slots"], read_token)
        weight = row.get("strength", 1.0)
        rows.append((row["id"], {key: value * weight for key, value in cues.items()}))
    # Bump version whenever encoding changes. Hash the features actually indexed.
    payload = json.dumps([2, dimensions, rows], sort_keys=True).encode()
    digest = hashlib.sha256(payload).hexdigest()
    path = Path(root) / "_memory/_agent/fields/episodic.npz"
    ids = [key for key, _ in rows]
    if not rebuild and path.is_file():
        try:
            with np.load(path, allow_pickle=False) as saved:
                if saved["digest"].item() == digest and saved["ids"].tolist() == ids:
                    wave = saved["wave"]
                    if saved["checksum"].item() == hashlib.sha256(wave.tobytes()).hexdigest():
                        return Field(dimensions, wave=wave, ids=ids)
        except (ValueError, KeyError, OSError, EOFError, zipfile.BadZipFile, TypeError):
            pass  # Interrupted writes or invalid caches are safe to replace.
    field = Field(dimensions)
    for key, cues in rows:
        field.add(key, cues)
    path.parent.mkdir(parents=True, exist_ok=True)
    with tempfile.NamedTemporaryFile(dir=path.parent, delete=False) as temp:
        name = Path(temp.name)
    try:
        with name.open("wb") as out:
            np.savez(out, wave=field.wave, ids=np.asarray(ids, dtype=str), digest=digest,
                     checksum=hashlib.sha256(field.wave.tobytes()).hexdigest())
        os.replace(name, path)
    finally:
        name.unlink(missing_ok=True)
    return field


def recall(slots=None, token=None, *, root_dir=".", dimensions=4096, limit=5,
           exact=False, bins=None, rebuild=False, as_of=None, consolidated=True, concept=None):
    """Rank named roles and/or a role-independent token. Exact mode skips waves."""
    slots = slots or {}
    if concept and (slots or token or exact or rebuild):
        raise ValueError("Use --concept alone as the Fourier cue")
    if not (slots or token or rebuild or concept) or limit < 1:
        raise ValueError("Supply a query and a positive result limit")
    validate_catalog(root_dir)
    records = sorted(load_instances(root_dir), key=lambda r: r["id"])
    read = lru_cache(None)(lambda key: load_token(key, root_dir))
    for key in [*slots.values(), *([token] if token else [])]:
        read(key)
    if slots.keys() - {role for row in records for role in row["slots"]}:
        return []
    if exact:
        return [dict(row, score=1.0) for row in records
                if slots.items() <= row["slots"].items()
                and (not token or token in row["slots"].values())][:limit]
    query = {f"role:{role}={key}": 1.0 for role, key in slots.items()}
    if token:
        query[f"token:{token}"] = 1.0
    if concept:
        from .concepts import discover
        proposal = next((item for item in discover(records) if item["id"] == concept), None)
        if not proposal:
            raise ValueError(f"Unknown or unsupported concept: {concept}")
        # Field.search normalizes by total cue weight, giving a mean member cue.
        query = {f"role:{proposal['member_role']}={key}": 1.0 for key in proposal["members"]}
    life = state_for(records, root_dir, as_of)
    gains = factors(consolidate(records)) if consolidated else {}
    for row in records:
        key = row["id"]
        row["consolidated"] = key in gains
        row["strength"] = life[key]["strength"] * gains.get(key, 1.0)
    field = get_field(root_dir, records, read, dimensions, rebuild)
    if not query or not records:
        return []
    by_id = {row["id"]: row for row in records}
    return [dict(by_id[key], score=float(score))
            for key, score in field.search(query, bins=bins)[:limit]]
