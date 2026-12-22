# Loom OS

**Ark nodes** weave **vehicles** (browserless container analogs for apps, AI/ML, phone/iPad targets) on stacked **Kagome** lattices, with **ML-KEM / X25519** sealed **vaults** (fingerprints + API allowlists only) and **qurl** (quantum-aware curl hybrid).

**License:** [CC BY-NC-ND 4.0](LICENSE) · **Notice:** [NOTICE](NOTICE) · **Security:** [SECURITY.md](SECURITY.md)

## Quick start

```bash
# core (numpy)
pip install -e .

# optional
pip install -e ".[pqc]"      # liboqs-python + cryptography
pip install -e ".[quantum]"  # qiskit + matplotlib

python -m loom_os status
python -m loom_os weave hearth-ui --kind app --layers 3
python -m loom_os list
python -m loom_os export

python examples/weave_demo.py
```

Open `loom.html` for a **Python-free** HTML loom language sketch (client-side weave + SHA-256 seal).

## Concepts

| Piece | Role |
|-------|------|
| **Ark node** | Digital electric light weaver — orchestrates weave/probe/export |
| **Loom** | Engine that binds VehicleSpec + Vault + KagomeStack |
| **Vehicle** | Lightweight unit (app / ai / ml / phone / ipad) — not Docker; browserless by default |
| **Vault** | Sub-container: key *fingerprints*, network fingerprints, API allowlist; ML-KEM-768 when available |
| **Kagome stack** | Layered lattice matrices → weave signal / topology |
| **qurl** | HTTPS client with optional `X-Loom-Weave-Id` / `X-Loom-Vault-SHA256` headers |
| **Qiskit** (optional) | Maps weave signal to a small circuit PNG |

## Public-repo safety

- Vaults never store raw secrets — only hashes and allowlists.
- Manifests are safe to share as construction blueprints.
- Keep real signing offline / hardware-backed.

## Attribution

Copyright (c) 2026 j-mosij. Redistribution requires credit under CC BY-NC-ND 4.0.
