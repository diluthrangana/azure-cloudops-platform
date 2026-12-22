#!/usr/bin/env python3
"""Validate real Prometheus config and safe synthetic alert evaluation."""
import sys
import lab

lab.guard()
lab.prepare()
base = ["docker", "run", "--rm", "--network", "none", "--read-only", "--cap-drop", "ALL",
        "--tmpfs", "/tmp:rw,noexec,nosuid,uid=65534,gid=65534,mode=0700,size=64m",
        "--security-opt", "no-new-privileges", "--entrypoint", "/bin/promtool",
        "-v", f"{lab.ROOT / 'monitoring/prometheus'}:/etc/prometheus:ro", lab.LOCK["prometheus"]]
for arguments in (["check", "config", "/etc/prometheus/prometheus.yml"],
                  ["test", "rules", "/etc/prometheus/alerts.test.yml"]):
    result = lab.run(base + arguments, timeout=60, check=False)
    print(result.stdout.decode())
    if result.returncode:
        print(result.stderr.decode(), file=sys.stderr)
        sys.exit(result.returncode)
print("PASS monitored configuration and synthetic low-space/healthy-space alert cases; no disk filling")
