#!/usr/bin/env python3
"""Read-only scoped Azure operations; cloud mutation remains deliberately blocked."""
import argparse
import datetime as dt
import json
from pathlib import Path
import re
import subprocess
import sys

MUTATIONS = {"start", "restart", "deallocate", "resize", "recreate", "cleanup", "plan", "deploy"}


def az(*args):
    result = subprocess.run(["az", *args, "--only-show-errors", "--output", "json"],
                            capture_output=True, timeout=60)
    if result.returncode:
        raise RuntimeError("Azure read failed; authentication, scope or permission requires private review")
    return json.loads(result.stdout)


def cost_report(worksheet):
    required = {"verified_utc", "expiry_utc", "spending_protection", "credit_usd", "items"}
    if not required.issubset(worksheet):
        raise ValueError("Private worksheet is incomplete")
    now = dt.datetime.now(dt.timezone.utc)
    verified = dt.datetime.fromisoformat(worksheet["verified_utc"])
    expires = dt.datetime.fromisoformat(worksheet["expiry_utc"])
    if verified.tzinfo is None or expires.tzinfo is None:
        raise ValueError("Worksheet dates must have timezone offsets")
    if verified > now or now - verified > dt.timedelta(hours=24) or expires <= now:
        raise ValueError("Cost verification is stale, in the future or expired")
    if worksheet["spending_protection"] != "portal-verified-no-personal-billing":
        raise ValueError("Verified billing protection is required; budgets are not caps")
    categories = {"compute", "disks", "public-ip", "peering", "egress", "storage", "logs", "backup", "state", "native-services"}
    if {item["category"] for item in worksheet["items"]} != categories:
        raise ValueError("Itemize every required cost category, including explicit zero quantities")
    total = 0.0
    for item in worksheet["items"]:
        if not str(item.get("source", "")).startswith("https://") or not item.get("sku"):
            raise ValueError("Each cost line needs a reviewed HTTPS source and SKU/disabled reason")
        for key in ("unit_usd", "quantity"):
            if type(item[key]) not in (int, float) or not 0 <= item[key] < 1e9:
                raise ValueError("Cost quantities must be finite nonnegative numbers")
        total += item["unit_usd"] * item["quantity"]
    credit = worksheet["credit_usd"]
    if type(credit) not in (int, float) or not total * 1.25 <= credit < 1e9:
        raise ValueError("Verified credit must cover estimate plus 25% contingency")
    return {"estimated_credit_consumption_usd": round(total, 4),
            "personal_cost": "not established by this script; manual account verification required",
            "approval": "BLOCKED: worksheet validation is not deployment authorization"}


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("action", choices=sorted(MUTATIONS | {"inventory", "status", "health", "diagnostics", "orphans", "preflight", "estimate"}))
    parser.add_argument("--scope", type=Path, help="Ignored private JSON: subscription_id, resource_group, environment")
    parser.add_argument("--worksheet", type=Path)
    args = parser.parse_args()
    if args.action in MUTATIONS:
        raise RuntimeError("BLOCKED: no reviewed live deployment/cleanup release exists. Obtain explicit operation approval, verified billing protection and protected execution controls. No Azure command ran.")
    if args.action in ("preflight", "estimate"):
        if args.worksheet is None:
            raise RuntimeError("BLOCKED: account offer, credits, spending protection, regional SKU/prices, quotas and approval are unverified. Local-only fallback.")
        print(json.dumps(cost_report(json.loads(args.worksheet.read_text())), indent=2))
        return 2
    if args.scope is None:
        raise RuntimeError("A private exact subscription/resource-group scope is required")
    scope = json.loads(args.scope.read_text())
    subscription = scope["subscription_id"]
    group = scope["resource_group"]
    environment = scope["environment"]
    if not re.fullmatch(r"[0-9a-fA-F-]{36}", subscription) or not re.fullmatch(r"acops-[a-z0-9-]+-rg", group):
        raise ValueError("Malformed private scope")
    account = az("account", "show", "--subscription", subscription)
    if account["id"].lower() != subscription.lower() or account["state"] != "Enabled":
        raise RuntimeError("Selected subscription is not the exact enabled scope")
    resource_group = az("group", "show", "--subscription", subscription, "--name", group)
    tags = resource_group.get("tags") or {}
    if tags.get("project") != "azurecloudops" or tags.get("environment") != environment or not tags.get("owner"):
        raise RuntimeError("Resource group ownership tags do not match approved scope")
    resources = az("resource", "list", "--subscription", subscription, "--resource-group", group)
    # Public-safe summary only. Names, addresses and subscription/tenant IDs are withheld.
    summary = {}
    unowned = 0
    for resource in resources:
        if (resource.get("tags") or {}).get("project") != "azurecloudops":
            unowned += 1
            continue
        summary[resource["type"]] = summary.get(resource["type"], 0) + 1
    print(json.dumps({"resource_counts": summary, "unowned_resources_preserved": unowned,
                      "action": args.action, "mutations": 0}, indent=2))
    if args.action in ("status", "health"):
        machines = az("vm", "list", "--show-details", "--subscription", subscription, "--resource-group", group)
        states = [vm.get("powerState", "unknown") for vm in machines
                  if (vm.get("tags") or {}).get("project") == "azurecloudops"]
        print(json.dumps({"power_states": states, "guest_health": "not measured"}))
    if args.action in ("orphans", "diagnostics"):
        print("BLOCKED detailed orphan/dependency and potentially billable diagnostics need a reviewed private procedure; no deletion candidate is inferred from inventory alone")
        return 2
    return 0


if __name__ == "__main__":
    try:
        sys.exit(main())
    except (RuntimeError, ValueError, OSError, KeyError, subprocess.SubprocessError) as error:
        # Scope JSON may contain identifiers; never print arbitrary values/errors from that file.
        if isinstance(error, (RuntimeError, ValueError)):
            print(str(error), file=sys.stderr)
        else:
            print("BLOCKED private scope/CLI operation failed; no mutation performed", file=sys.stderr)
        sys.exit(2)
