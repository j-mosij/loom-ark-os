"""Vehicle — lightweight weave unit (browserless container analog for apps / AI / mobile)."""

from __future__ import annotations

import json
import time
import uuid
from dataclasses import dataclass, field
from pathlib import Path
from typing import Any, Dict, List, Optional

from .vault import Vault
from .kagome import KagomeStack


@dataclass
class VehicleSpec:
    name: str
    kind: str = "app"
    image_ref: str = "loom://local/blank"
    env: Dict[str, str] = field(default_factory=dict)
    ports: List[int] = field(default_factory=list)
    browserless: bool = True
    layers: int = 3
    lattice_size: int = 6


@dataclass
class Vehicle:
    id: str
    spec: VehicleSpec
    vault: Vault
    kagome: KagomeStack
    created_at: float
    status: str = "woven"
    meta: Dict[str, Any] = field(default_factory=dict)

    @classmethod
    def weave(cls, spec: VehicleSpec, vault: Optional[Vault] = None) -> "Vehicle":
        vid = str(uuid.uuid4())[:12]
        v = vault or Vault(name=f"vault-{spec.name}")
        if not v.api_allowlist:
            v.add_api("^https?://api\\.github\\.com(/|$)")
        stack = KagomeStack(layers=spec.layers, size=spec.lattice_size)
        signal = stack.weave_signal(seed=spec.name.encode("utf-8"))
        v.seal()
        return cls(
            id=vid,
            spec=spec,
            vault=v,
            kagome=stack,
            created_at=time.time(),
            status="woven",
            meta={"signal_norm": float(sum(abs(x) for x in signal)), "browserless": spec.browserless},
        )

    def to_dict(self) -> Dict[str, Any]:
        return {
            "id": self.id,
            "name": self.spec.name,
            "kind": self.spec.kind,
            "image_ref": self.spec.image_ref,
            "status": self.status,
            "created_at": self.created_at,
            "env_keys": list(self.spec.env.keys()),
            "ports": self.spec.ports,
            "browserless": self.spec.browserless,
            "vault": self.vault.attestation or self.vault.seal(),
            "kagome": self.kagome.to_dict(),
            "meta": self.meta,
        }

    def export(self, path: Path) -> Path:
        path = Path(path)
        path.parent.mkdir(parents=True, exist_ok=True)
        path.write_text(json.dumps(self.to_dict(), indent=2) + "\n", encoding="utf-8")
        return path
