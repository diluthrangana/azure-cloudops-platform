#!/usr/bin/env python3
"""Exercise the built application without external networking or DB credentials."""
import sys
import lab

lab.guard()
result = lab.run(["docker", "run", "--rm", "--network", "none", "--read-only", "--cap-drop", "ALL",
                  "--security-opt", "no-new-privileges", "--memory", "160m", "--pids-limit", "64",
                  "-v", f"{lab.ROOT / 'tests/integration/app_contract.py'}:/tests/app_contract.py:ro",
                  "azurecloudops-demo:local", "python", "/tests/app_contract.py"], timeout=45, check=False)
print(result.stdout.decode())
print(result.stderr.decode())
sys.exit(result.returncode)
