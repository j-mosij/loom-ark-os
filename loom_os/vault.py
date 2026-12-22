"""ML-KEM FIPS-oriented vault — sub-container for keys/APIs (attestation, not wallet)."""

from __future__ import annotations

import hashlib
import hmac
import json
import secrets
from dataclasses import dataclass, field
from pathlib import Path
from typing import Any, Dict, Optional

try:
    import oqs  # type: ignore
except ImportError:
    oqs = None

try:
    from cryptography.hazmat.primitives.asymmetric.x25519 import X25519PrivateKey
    from cryptography.hazmat.primitives import serialization, hashes
    from cryptography.hazmat.primitives.kdf.hkdf import HKDF
except ImportError:
    X25519PrivateKey = None  # type: ignore


@dataclass
class Vault:
    name: str = "vault"
    slots: Dict[str, str] = field(default_factory=dict)
    api_allowlist: list[str] = field(default_factory=list)
    attestation: Dict[str, Any] = field(default_factory=dict)

    def register_fingerprint(self, label: str, material: bytes) -> str:
        fp = hashlib.sha256(material).hexdigest()
        self.slots[label] = fp
        return fp

    def add_api(self, pattern: str) -> None:
        if pattern not in self.api_allowlist:
            self.api_allowlist.append(pattern)

    def seal(self, kem_alg: str = "ML-KEM-768") -> Dict[str, Any]:
        body = json.dumps(
            {"name": self.name, "slots": self.slots, "api_allowlist": self.api_allowlist},
            sort_keys=True,
        ).encode("utf-8")
        digest = hashlib.sha256(body).hexdigest()
        record: Dict[str, Any] = {
            "mode": "digest-only-fallback",
            "algorithm": kem_alg,
            "sha256": digest,
            "slots": dict(self.slots),
            "api_allowlist": list(self.api_allowlist),
        }
        if oqs is not None and kem_alg in oqs.get_enabled_kem_mechanisms():
            with oqs.KeyEncapsulation(kem_alg) as kem:
                public_key = kem.generate_keypair()
                ciphertext, shared_secret = kem.encap_secret(public_key)
            tag = hmac.new(shared_secret, body, hashlib.sha256).hexdigest()
            record.update({
                "mode": "liboqs-mlkem",
                "hmac_sha256": tag,
                "public_key_bytes": len(public_key),
                "ciphertext_bytes": len(ciphertext),
            })
        elif X25519PrivateKey is not None:
            priv = X25519PrivateKey.generate()
            peer = X25519PrivateKey.generate()
            shared = priv.exchange(peer.public_key())
            key = HKDF(algorithm=hashes.SHA256(), length=32, salt=None, info=b"loom-os-vault-x25519").derive(shared)
            tag = hmac.new(key, body, hashlib.sha256).hexdigest()
            pub = priv.public_key().public_bytes(encoding=serialization.Encoding.Raw, format=serialization.PublicFormat.Raw)
            record.update({
                "mode": "x25519-hkdf-hmac",
                "hmac_sha256": tag,
                "ephemeral_public_key_hex": pub.hex(),
                "curve": "X25519",
            })
        else:
            key = secrets.token_bytes(32)
            record["hmac_sha256"] = hmac.new(key, body, hashlib.sha256).hexdigest()
            record["note"] = "install liboqs-python or cryptography for stronger seal"
        self.attestation = record
        return record

    def write(self, path: Path) -> Path:
        path = Path(path)
        path.parent.mkdir(parents=True, exist_ok=True)
        if not self.attestation:
            self.seal()
        path.write_text(json.dumps(self.attestation, indent=2) + "\n", encoding="utf-8")
        return path
