#!/usr/bin/env python3
"""Validate synthetic client requirements and generate a non-deploying handover."""
import argparse
import ipaddress
import json
from pathlib import Path
import re


def validate(document):
    if document.get("profile") not in ("local", "azure-core"):
        raise ValueError("profile must be local or azure-core; native deployment remains disabled")
    clients = document.get("clients", {})
    if not isinstance(clients, dict) or not 1 <= len(clients) <= 3:
        raise ValueError("Provide one to three synthetic clients")
    occupied = [ipaddress.ip_network("10.0.0.0/16"), ipaddress.ip_network("172.16.100.0/24")]
    for name, client in clients.items():
        if not re.fullmatch(r"client-[a-z]", name):
            raise ValueError("Use synthetic client aliases such as client-a")
        required = {"vnet_cidr", "app_cidr", "db_cidr", "app_count", "public"}
        if set(client) != required:
            raise ValueError(f"{name}: exact required fields are {sorted(required)}")
        vnet, app, database = (ipaddress.ip_network(client[key], strict=True)
                                for key in ("vnet_cidr", "app_cidr", "db_cidr"))
        if vnet.version != 4 or vnet.prefixlen != 16 or not vnet.subnet_of(ipaddress.ip_network("10.0.0.0/8")):
            raise ValueError(f"{name}: core composition supports canonical 10.x.0.0/16 only")
        if any(vnet.overlaps(existing) for existing in occupied):
            raise ValueError(f"{name}: address space overlaps hub, VPN or another client")
        occupied.append(vnet)
        if any(net.version != 4 or net.prefixlen != 24 or not net.subnet_of(vnet) for net in (app, database)) or app.overlaps(database):
            raise ValueError(f"{name}: distinct nested /24 app and database subnets required")
        if type(client["app_count"]) is not int or client["app_count"] not in (1, 2):
            raise ValueError(f"{name}: one or two application VMs supported")
        if type(client["public"]) is not bool:
            raise ValueError(f"{name}: public must be a boolean")
    return clients


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("requirements", type=Path)
    parser.add_argument("--output", type=Path, default=Path(".local/onboarding"))
    args = parser.parse_args()
    document = json.loads(args.requirements.read_text())
    clients = validate(document)
    args.output.mkdir(parents=True, exist_ok=True)
    config = {"enabled": False, "profile": document["profile"], "clients": clients}
    (args.output / "clients.tfvars.json").write_text(json.dumps(config, indent=2) + "\n")
    lines = ["# Client onboarding handover", "", f"Profile: {document['profile']}. Configuration validated; **not deployed**.",
             "", "| Client | Application tier | Database tier | App count | Exposure |", "| --- | --- | --- | --- | --- |"]
    lines.extend(f"| {name} | {data['app_cidr']} | {data['db_cidr']} | {data['app_count']} | {'Public gateway' if data['public'] else 'Private/VPN'} |"
                 for name, data in clients.items())
    lines += ["", "Database: PostgreSQL TCP 5432; distinct credentials; no public DB or SSH.",
              "", "Pending handover gates: security review; exact image/SKU and region; monitoring ownership; backup retention and restore evidence; account-specific cost review; manual cloud approval.",
              "", "The current local Compose lab exercises client-a and client-b. Adding a third local client still requires extending the Compose topology; Terraform uses this configuration map without copying modules."]
    (args.output / "handover.md").write_text("\n".join(lines) + "\n")
    print(f"PASS validated {len(clients)} clients; disabled Terraform configuration and handover generated")


if __name__ == "__main__":
    try:
        main()
    except (ValueError, OSError, KeyError) as error:
        raise SystemExit(f"FAIL {error}") from None
