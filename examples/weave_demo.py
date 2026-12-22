#!/usr/bin/env python3
"""Demo: weave a few vehicles on an Ark node."""

from loom_os import ArkNode

def main():
    ark = ArkNode(name="ark-demo", workdir="./loom-work-demo")
    print("status:", ark.status())

    for name, kind in [("hearth-ui", "app"), ("q-fold-ml", "ml"), ("edge-phone", "phone")]:
        v = ark.weave_vehicle(name, kind=kind, layers=3, lattice_size=6)
        mode = (v.vault.attestation or {}).get("mode")
        print(f"woven {v.id} name={name} kind={kind} vault={mode}")

    print("list:", ark.list_vehicles())
    path = ark.export_registry()
    print("registry:", path)

if __name__ == "__main__":
    main()
