"""Deterministic Fourier primitives for holographic semantic memory.

Every label maps to a unit-modulus phase vector. Memories are stored as a
superposition of their ID vector bound to each weighted cue vector. Search
unbinds query cues and correlates the result with the stored ID vectors.
"""

from __future__ import annotations

from hashlib import sha256
import math
from typing import Mapping, Sequence

import numpy as np


def phase(label: str, dimensions: int = 4096) -> np.ndarray:
    """Return a reproducible unit phase vector for a string label."""
    if not isinstance(label, str) or not label:
        raise ValueError("label must be a non-empty string")
    if isinstance(dimensions, bool) or not isinstance(dimensions, int) or dimensions <= 0:
        raise ValueError("dimensions must be a positive integer")
    seed = int.from_bytes(sha256(label.encode("utf-8")).digest()[:8], "little")
    angles = np.random.default_rng(seed).random(dimensions) * (2 * np.pi)
    return np.exp(1j * angles)


def _features(features: Mapping[str, float]) -> dict[str, float]:
    if not isinstance(features, Mapping) or not features:
        raise ValueError("features must be a non-empty mapping")
    clean: dict[str, float] = {}
    for label, weight in features.items():
        if not isinstance(label, str) or not label:
            raise ValueError("feature labels must be non-empty strings")
        if isinstance(weight, bool):
            raise ValueError("feature weights must be finite numbers")
        try:
            value = float(weight)
        except (TypeError, ValueError) as exc:
            raise ValueError("feature weights must be finite numbers") from exc
        if not math.isfinite(value):
            raise ValueError("feature weights must be finite numbers")
        clean[label] = value
    if not any(clean.values()):
        raise ValueError("at least one feature weight must be non-zero")
    return clean


class Field:
    """A persistent complex field containing cue-bound ID phase vectors."""

    def __init__(
        self,
        dimensions: int = 4096,
        wave: np.ndarray | Sequence[complex] | None = None,
        ids: Sequence[str] | None = None,
    ) -> None:
        if isinstance(dimensions, bool) or not isinstance(dimensions, int) or dimensions <= 0:
            raise ValueError("dimensions must be a positive integer")
        self.dimensions = dimensions
        if wave is None:
            self.wave = np.zeros(dimensions, dtype=np.complex128)
        else:
            arr = np.asarray(wave, dtype=np.complex128)
            if arr.shape != (dimensions,) or not np.isfinite(arr).all():
                raise ValueError("wave must be a finite vector matching dimensions")
            self.wave = arr.copy()
        self.ids = list(ids or [])
        if any(not isinstance(memory_id, str) or not memory_id for memory_id in self.ids):
            raise ValueError("ids must contain non-empty strings")
        if len(set(self.ids)) != len(self.ids):
            raise ValueError("ids must be unique")

    def add(self, memory_id: str, features: Mapping[str, float]) -> None:
        """Bind a memory ID to its weighted cue superposition and add it."""
        if not isinstance(memory_id, str) or not memory_id:
            raise ValueError("memory_id must be a non-empty string")
        if memory_id in self.ids:
            raise ValueError(f"memory_id already exists: {memory_id}")
        items = _features(features)
        cue = np.zeros(self.dimensions, dtype=np.complex128)
        for label, weight in items.items():
            cue += weight * phase(label, self.dimensions)
        id_wave = phase(f"event:{memory_id}", self.dimensions)
        self.wave += id_wave * cue
        self.ids.append(memory_id)

    def search(
        self, features: Mapping[str, float], bins: int | None = None
    ) -> list[tuple[str, float]]:
        """Rank IDs by real unbound correlation over the retained bins.

        Each query cue is independently unbound. Its weighted correlation is
        accumulated and normalized by total absolute query weight, so callers
        can use partial or weighted queries. No score threshold is applied.
        """
        query = _features(features)
        if bins is None:
            retained = self.dimensions
        elif isinstance(bins, bool) or not isinstance(bins, int) or not 0 < bins <= self.dimensions:
            raise ValueError("bins must be an integer from 1 through dimensions")
        else:
            retained = bins
        if not self.ids:
            return []

        total_weight = sum(abs(weight) for weight in query.values())
        cue = np.zeros(retained, dtype=np.complex128)
        for label, weight in query.items():
            cue += weight * phase(label, self.dimensions)[:retained]
        decoded = self.wave[:retained] * cue.conj()
        scores = []
        # Stream candidates so search uses O(D) scratch space rather than an
        # additional N-by-D matrix of regenerated ID vectors.
        for memory_id in self.ids:
            id_vector = phase(f"event:{memory_id}", self.dimensions)[:retained]
            scores.append(float((id_vector.conj() @ decoded).real / (retained * total_weight)))
        ranked = sorted(zip(self.ids, scores), key=lambda pair: (-pair[1], pair[0]))
        return ranked


def interference_score(decoded: np.ndarray, reference: np.ndarray) -> float:
    """Measure correlation by the integrated IFFT intensity fringe.

    Difference between constructive and destructive interference cancels the
    background energy and equals the real Fourier-domain inner product.
    """
    left = np.asarray(decoded, dtype=np.complex128)
    right = np.asarray(reference, dtype=np.complex128)
    if left.ndim != 1 or right.shape != left.shape or left.size == 0:
        raise ValueError("decoded and reference must be non-empty equal-length vectors")
    if not np.isfinite(left).all() or not np.isfinite(right).all():
        raise ValueError("vectors must contain finite values")
    x = np.fft.ifft(left)
    ref = np.fft.ifft(right)
    fringe = ((np.abs(x + ref) ** 2 - np.abs(x - ref) ** 2) / 4).sum()
    return float(fringe.real)
