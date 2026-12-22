#!/usr/bin/env python3
"""CLI: python -m loom_os ..."""

from __future__ import annotations

import argparse
import json
import sys

from .ark_node import ArkNode


def main(argv: list[str] | None = None) -> int:
    p = argparse.ArgumentParser(prog="loom-os", description="Loom OS — Ark node vehicle weaver")
    p.add_argument("--workdir", default="./loom-work")
    p.add_argument("--name", default="ark-0")
    sub = p.add_subparsers(dest="cmd", required=True)

    sub.add_parser("status")

    w = sub.add_parser("weave")
    w.add_argument("vehicle_name")
    w.add_argument("--kind", default="app", choices=["app", "ai", "ml", "phone", "ipad", "generic"])
    w.add_argument("--image", default="loom://local/blank")
    w.add_argument("--layers", type=int, default=3)
    w.add_argument("--lattice", type=int, default=6)

    sub.add_parser("list")

    pr = sub.add_parser("probe")
    pr.add_argument("url")
    pr.add_argument("--vehicle", default=None)

    sub.add_parser("export")

    args = p.parse_args(argv)
    node = ArkNode(name=args.name, workdir=args.workdir)

    if args.cmd == "status":
        print(json.dumps(node.status(), indent=2))
        return 0
    if args.cmd == "weave":
        v = node.weave_vehicle(
            args.vehicle_name,
            kind=args.kind,
            image_ref=args.image,
            layers=args.layers,
            lattice_size=args.lattice,
        )
        print(json.dumps({"id": v.id, "name": v.spec.name, "kind": v.spec.kind, "vault_mode": (v.vault.attestation or {}).get("mode")}, indent=2))
        return 0
    if args.cmd == "list":
        print(json.dumps(node.list_vehicles(), indent=2))
        return 0
    if args.cmd == "probe":
        print(json.dumps(node.probe(args.url, args.vehicle), indent=2))
        return 0
    if args.cmd == "export":
        path = node.export_registry()
        print(json.dumps({"registry": str(path)}, indent=2))
        return 0
    return 1


if __name__ == "__main__":
    sys.exit(main())
