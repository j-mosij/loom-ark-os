"""Stacked Kagome lattice matrices — structural weave substrate for Loom OS."""

from __future__ import annotations

import math
from typing import List, Tuple

import numpy as np


def kagome_matrix(n: int = 6) -> np.ndarray:
    n = max(3, int(n))
    m = np.zeros((n, n), dtype=np.float64)
    for i in range(n):
        for j in range(n):
            if i == j:
                m[i, j] = 0.0
                continue
            dx = min(abs(i - j), n - abs(i - j))
            if dx == 1:
                m[i, j] = 1.0
            elif dx == 2:
                m[i, j] = 0.5
            else:
                m[i, j] = 0.15 / (1 + dx)
            if (i + j) % 3 == 0 and dx > 0:
                m[i, j] *= 0.25
    m = 0.5 * (m + m.T)
    return m


class KagomeStack:
    def __init__(self, layers: int = 3, size: int = 6):
        self.layers = max(1, int(layers))
        self.size = max(3, int(size))
        self.stack: List[np.ndarray] = [
            kagome_matrix(self.size) * (0.7 + 0.3 * math.sin(L + 1))
            for L in range(self.layers)
        ]

    def weave_signal(self, seed: bytes | None = None) -> np.ndarray:
        acc = np.zeros(self.size, dtype=np.float64)
        for L, mat in enumerate(self.stack):
            v = mat.sum(axis=1)
            phase = (L + 1) * 0.37
            acc += v * math.cos(phase)
        if seed:
            h = sum(seed) % 997
            acc = acc * (1.0 + (h % 50) / 100.0)
        n = np.linalg.norm(acc)
        if n > 1e-12:
            acc = acc / n
        return acc

    def adjacency_list(self, layer: int = 0, threshold: float = 0.4) -> List[Tuple[int, int, float]]:
        mat = self.stack[layer % self.layers]
        edges = []
        for i in range(self.size):
            for j in range(i + 1, self.size):
                if mat[i, j] >= threshold:
                    edges.append((i, j, float(mat[i, j])))
        return edges

    def to_dict(self) -> dict:
        return {
            "layers": self.layers,
            "size": self.size,
            "signal": self.weave_signal().tolist(),
            "edges_layer0": [
                {"a": a, "b": b, "w": round(w, 4)} for a, b, w in self.adjacency_list()
            ],
        }
