#!/usr/bin/env python3
"""Parse repository YAML using the existing Ansible interpreter's PyYAML."""
from pathlib import Path
import subprocess
import sys

import yaml

root = Path(__file__).resolve().parents[1]
paths = subprocess.check_output(["git", "ls-files", "--cached", "--others", "--exclude-standard", "-z"], cwd=root).split(b"\0")
count = 0
for name in sorted(set(path.decode() for path in paths if path)):
    if Path(name).suffix not in (".yaml", ".yml"):
        continue
    with (root / name).open() as stream:
        list(yaml.safe_load_all(stream))
    count += 1
print(f"PASS {count} YAML files parse (schema/runtime checks are separate)")
