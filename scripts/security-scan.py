#!/usr/bin/env python3
"""Local configuration policy and official PyPI advisory checks; not a pentest."""
import argparse
import json
from pathlib import Path
import subprocess
import sys
import urllib.request

import lab


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("--offline", action="store_true")
    args = parser.parse_args()
    subprocess.run([sys.executable, str(lab.ROOT / "scripts/repository-check.py")], check=True)
    lab.guard()
    lab.prepare()
    config = json.loads(lab.compose("config", "--format", "json").stdout)
    for name, service in config["services"].items():
        assert not service.get("privileged", False), f"Privileged service: {name}"
        assert service.get("cap_drop") == ["ALL"], f"Capabilities not dropped: {name}"
        assert service.get("read_only"), f"Writable root: {name}"
        assert "no-new-privileges:true" in service["security_opt"]
        for mount in service.get("volumes", []):
            assert "docker.sock" not in mount.get("source", ""), "Docker socket exposure"
        for port in service.get("ports", []):
            assert port.get("host_ip") == "127.0.0.1", f"Non-loopback port: {name}"
        if name.startswith("db-") or name.startswith("app-") or name == "private-gateway":
            assert not service.get("ports"), f"Direct private port exposure: {name}"
        if "build" not in service:
            assert "@sha256:" in service["image"], f"Unpinned image: {name}"
    print("PASS Compose exposure, privileges, mounts, capabilities and image policy")
    findings = []
    if args.offline:
        print("SKIPPED online dependency advisory check (--offline)")
    else:
        for line in (lab.ROOT / "applications/demo-service/requirements.lock").read_text().splitlines():
            if not line or line.startswith("#"):
                continue
            name, version = line.split()[0].split("==")
            with urllib.request.urlopen(f"https://pypi.org/pypi/{name}/{version}/json", timeout=30) as response:
                package = json.load(response)
            for item in package.get("vulnerabilities", []):
                if not item.get("withdrawn"):
                    findings.append(f"{name} {version}: {item['id']}")
        if findings:
            print("\n".join("FAIL advisory " + finding for finding in findings))
            return 1
        print("PASS official PyPI reports no non-withdrawn advisories for locked Python dependencies at scan time")
    print("LIMITATION OS/image vulnerabilities, external IaC scanners and manual security review are separate checks")
    return 0


if __name__ == "__main__":
    try:
        sys.exit(main())
    except (AssertionError, OSError, ValueError, RuntimeError, subprocess.SubprocessError) as error:
        print(f"FAIL security scan: {error}", file=sys.stderr)
        sys.exit(1)
