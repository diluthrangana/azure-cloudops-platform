"""Resolve application dependencies in a disposable official Python container."""
import json
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import lab

lab.guard()
lab.prepare()
target = lab.ROOT / "applications/demo-service"
lab.run(["docker", "run", "--rm", "--cap-drop", "ALL", "--security-opt", "no-new-privileges",
         "--user", f"{__import__('os').getuid()}:{__import__('os').getgid()}",
         "-e", "PIP_DISABLE_PIP_VERSION_CHECK=1", "-v", f"{target}:/out",
         lab.LOCK["python"], "python", "-m", "pip", "install", "--dry-run", "--ignore-installed",
         "--no-cache-dir", "--only-binary=:all:", "--report", "/out/dependencies.local.json",
         "-r", "/out/requirements.in"], timeout=600)
report = json.loads((target / "dependencies.local.json").read_text())
lines = ["# Python 3.12 Linux amd64; official PyPI wheels; regenerate with scripts/lock-python.py."]
for item in sorted(report["install"], key=lambda item: item["metadata"]["name"].lower()):
    metadata = item["metadata"]
    digest = item["download_info"]["archive_info"]["hashes"]["sha256"]
    lines.append(f"{metadata['name']}=={metadata['version']} --hash=sha256:{digest}")
(target / "requirements.lock").write_text("\n".join(lines) + "\n")
print(f"Locked {len(report['install'])} dependencies with downloaded wheel hashes")
