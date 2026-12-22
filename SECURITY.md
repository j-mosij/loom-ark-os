# Security Policy

Report vulnerabilities privately via GitHub Security Advisories.

## Design boundaries

- **Vaults** seal fingerprints and API allowlists with ML-KEM-768 (when liboqs is present) or X25519/HMAC fallbacks. They are not wallets.
- **qurl** does not disable TLS and does not send secrets; optional headers carry weave id and vault digest only.
- **Ark nodes** write vehicle manifests under a local workdir; do not commit real secrets.
- Optional Qiskit path is visualization only.

Never place seed phrases or signing keys in vehicles, vaults, or HTML loom exports intended for public repos.
