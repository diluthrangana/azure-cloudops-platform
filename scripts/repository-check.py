#!/usr/bin/env python3
"""Check publishable repository files without printing potential secret values."""
import argparse
import hashlib
import json
from pathlib import Path
import re
import subprocess
import sys

ROOT = Path(__file__).resolve().parents[1]
LICENSE_HASH = "da8050cc33d688c741a1f223a847e3dba126a2b9ed5a6919bc85b3f4f5c1c699"


def candidates(staged=False):
    command = ["git", "diff", "--cached", "--name-only", "--diff-filter=ACMR", "-z"] if staged else [
        "git", "ls-files", "--cached", "--others", "--exclude-standard", "-z"]
    return sorted(set(item.decode() for item in subprocess.check_output(command, cwd=ROOT).split(b"\0") if item))


def scan(staged=False):
    errors = []
    paths = candidates(staged)
    if hashlib.sha256((ROOT / "LICENSE").read_bytes()).hexdigest() != LICENSE_HASH:
        errors.append("LICENSE: original bytes changed")
    patterns = [
        re.compile(r"-----BEGIN (?:OPENSSH|RSA|EC|DSA|ENCRYPTED)? ?PRIVATE KEY-----"),
        re.compile(r"\bgh[pousr]_[A-Za-z0-9]{30,}\b"),
        re.compile(r"\bAKIA[A-Z0-9]{16}\b"),
        re.compile(r"(?i)(?:password|token|client_secret)\s*[:=]\s*['\"][A-Za-z0-9_+/=-]{24,}['\"]"),
    ]
    for name in paths:
        path = ROOT / name
        if not path.is_file() or path.suffix == ".pdf" or name == "LICENSE":
            continue
        raw = subprocess.check_output(["git", "show", f":{name}"], cwd=ROOT) if staged else path.read_bytes()
        if path.suffix == ".png":
            if not name.startswith("screenshots/") or not raw.startswith(b"\x89PNG\r\n\x1a\n"):
                errors.append(f"{name}: unrecognized evidence image")
            continue  # Real evidence images require separate visual/privacy review.
        try:
            content = raw.decode("utf-8")
        except UnicodeError:
            errors.append(f"{name}: unexpected non-UTF-8 publishable file")
            continue
        for index, line in enumerate(content.splitlines(), 1):
            if any(pattern.search(line) for pattern in patterns):
                errors.append(f"{name}:{index}: possible sensitive content (value withheld)")
            if line.rstrip() != line:
                errors.append(f"{name}:{index}: trailing whitespace")
        if raw and not raw.endswith(b"\n"):
            errors.append(f"{name}: missing final newline")
        if b"\r\n" in raw:
            errors.append(f"{name}: CRLF outside preserved license")
        if path.suffix == ".json":
            try:
                json.loads(content)
            except ValueError:
                errors.append(f"{name}: invalid JSON")
        if path.suffix == ".md":
            for target in re.findall(r"\]\(([^)]+)\)", content):
                target = target.split("#")[0]
                if not target or "://" in target or target.startswith("mailto:"):
                    continue
                if not (path.parent / target).exists():
                    errors.append(f"{name}: broken relative Markdown link: {target}")
    samples = [".env", "secrets/credential", "infrastructure/environments/private.tfvars", "x.tfstate",
               "x.tfplan", "keys/private.pem", "ansible/inventory/hosts.yml", ".local/raw.json"]
    for sample in samples:
        if subprocess.run(["git", "check-ignore", "--no-index", "-q", sample], cwd=ROOT).returncode != 0:
            errors.append(f"Ignore boundary missing: {sample}")
    if errors:
        print("\n".join("FAIL " + error for error in errors))
        return 1
    print(f"PASS {len(paths)} publishable paths: license, UTF-8/LF, whitespace, links, ignore samples and heuristic secrets")
    print("LIMITATION heuristic scanning is not proof of no secrets; PDF and staged diffs need manual review")
    return 0


if __name__ == "__main__":
    parser = argparse.ArgumentParser()
    parser.add_argument("--staged", action="store_true")
    sys.exit(scan(parser.parse_args().staged))
