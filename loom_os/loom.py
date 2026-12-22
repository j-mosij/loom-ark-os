"""Loom — weave vehicles from specs and vaults."""

from __future__ import annotations

from typing import Optional

from .vehicle import Vehicle, VehicleSpec
from .vault import Vault


class Loom:
    """Central weave engine."""

    def weave(self, spec: VehicleSpec, vault: Optional[Vault] = None) -> Vehicle:
        return Vehicle.weave(spec, vault)
