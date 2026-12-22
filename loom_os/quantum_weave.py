"""Optional Qiskit weave — maps Kagome signal into a small circuit (visual / symbolic)."""

from __future__ import annotations

from pathlib import Path
from typing import Optional

import numpy as np


def render_signal_circuit(signal: np.ndarray, out_path: Optional[Path] = None) -> Optional[Path]:
    try:
        from qiskit import QuantumCircuit
        import matplotlib
        matplotlib.use("Agg")
        import matplotlib.pyplot as plt
    except ImportError:
        return None

    n = min(4, max(1, len(signal)))
    qc = QuantumCircuit(n, n)
    for i in range(n):
        theta = float(signal[i]) * 3.14159
        qc.h(i)
        qc.rz(theta, i)
    qc.measure(range(n), range(n))

    if out_path is None:
        return None
    out_path = Path(out_path)
    out_path.parent.mkdir(parents=True, exist_ok=True)
    fig = qc.draw(output="mpl")
    fig.savefig(out_path, dpi=140, bbox_inches="tight")
    plt.close(fig)
    return out_path
