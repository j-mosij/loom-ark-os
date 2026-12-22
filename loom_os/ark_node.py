"""Ark Node — digital electric light weaver."""

from __future__ import annotations

import json
import time
from pathlib import Path
from typing import Dict, List, Optional

from .vehicle import Vehicle, VehicleSpec
from .vault import Vault
from .loom import Loom
from .qurl import qurl
from .quantum_weave import render_signal_circuit


class ArkNode:
    def __init__(self, name: str = "ark-0", workdir: str | Path = "./loom-work"):
        self.name = name
        self.workdir = Path(workdir)
        self.workdir.mkdir(parents=True, exist_ok=True)
        self.loom = Loom()
        self.vehicles: Dict[str, Vehicle] = {}
        self.born_at = time.time()

    def weave_vehicle(
        self,
        name: str,
        kind: str = "app",
        image_ref: str = "loom://local/blank",
        env: Optional[dict] = None,
        ports: Optional[list] = None,
        layers: int = 3,
        lattice_size: int = 6,
    ) -> Vehicle:
        spec = VehicleSpec(
            name=name,
            kind=kind,
            image_ref=image_ref,
            env=env or {},
            ports=ports or [],
            browserless=True,
            layers=layers,
            lattice_size=lattice_size,
        )
        vault = Vault(name=f"vault-{name}")
        vault.register_fingerprint("network-demo", f"{self.name}:{name}".encode())
        vault.add_api("^https?://api\\.github\\.com(/|$)")
        v = self.loom.weave(spec, vault)
        self.vehicles[v.id] = v
        out = self.workdir / f"vehicle-{v.id}.json"
        v.export(out)
        sig = v.kagome.weave_signal(name.encode())
        render_signal_circuit(sig, self.workdir / f"circuit-{v.id}.png")
        return v

    def list_vehicles(self) -> List[dict]:
        return [
            {"id": v.id, "name": v.spec.name, "kind": v.spec.kind, "status": v.status}
            for v in self.vehicles.values()
        ]

    def probe(self, url: str, vehicle_id: Optional[str] = None) -> dict:
        weave_id = None
        vault_sha = None
        if vehicle_id and vehicle_id in self.vehicles:
            v = self.vehicles[vehicle_id]
            weave_id = v.id
            att = v.vault.attestation or v.vault.seal()
            vault_sha = att.get("sha256")
        r = qurl(url, weave_id=weave_id, vault_sha256=vault_sha)
        return {
            "ok": r.ok,
            "status": r.status,
            "url": r.url,
            "error": r.error,
            "body_preview": r.text()[:200] if r.body else "",
        }

    def status(self) -> dict:
        return {
            "node": self.name,
            "kind": "ark-node",
            "role": "digital-electric-light-weaver",
            "vehicles": len(self.vehicles),
            "workdir": str(self.workdir),
            "uptime_s": round(time.time() - self.born_at, 1),
        }

    def export_registry(self) -> Path:
        path = self.workdir / "ark-registry.json"
        data = {
            "node": self.status(),
            "vehicles": [v.to_dict() for v in self.vehicles.values()],
        }
        path.write_text(json.dumps(data, indent=2) + "\n", encoding="utf-8")
        return path
