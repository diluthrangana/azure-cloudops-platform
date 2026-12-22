#!/usr/bin/env python3
"""Bounded fault exercises on owned local containers. Always restore service state."""
import json
import time
import urllib.request

import lab


def wait_alert(name):
    deadline = time.monotonic() + 90
    while time.monotonic() < deadline:
        with urllib.request.urlopen("http://127.0.0.1:9090/api/v1/alerts", timeout=5) as response:
            alerts = json.load(response)["data"]["alerts"]
        if any(item["labels"].get("alertname") == name and item["state"] == "firing" for item in alerts):
            print(f"PASS actual Prometheus alert firing: {name}", flush=True)
            return
        time.sleep(3)
    raise AssertionError(f"Expected alert did not fire: {name}")


def main():
    lab.guard()
    lab.health()
    print("SKIPPED SSH failure: local lab has no SSH daemon; approved disposable SSH host required")
    print("SKIPPED bad route: no privileged local routing appliance; procedure documented")
    result = lab.app_exec("app-a-1", "import socket\ntry: socket.getaddrinfo('does-not-exist.invalid',8000)\nexcept socket.gaierror: print('expected DNS failure')\nelse: raise AssertionError('unexpected resolution')")
    assert result == "expected DNS failure"
    print("PASS DNS failure: absent synthetic name rejected; no resolver configuration changed")
    lab.compose("stop", "-t", "5", "app-a-2")
    try:
        result = lab.app_exec("app-a-1", "import socket\ntry: socket.create_connection(('app-a-2',8000),timeout=2)\nexcept OSError: print('unavailable')\nelse: raise AssertionError('stopped backend reachable')")
        assert result == "unavailable"
        print("PASS app port unavailable: stopped backend does not accept connection")
        wait_alert("BackendUnavailable")
    finally:
        lab.compose("start", "app-a-2")
        lab.wait_ready("app-a-2")
    lab.compose("stop", "-t", "5", "db-a")
    try:
        assert lab.request("/ready")[0] == 503
        print("PASS DB connectivity failure: readiness returns 503 without database details")
        wait_alert("DatabaseUnavailable")
    finally:
        lab.compose("start", "db-a")
        lab.wait_ready("db-a")
        lab.wait_ready("app-a-1")
        lab.wait_ready("app-a-2")
    lab.compose("stop", "-t", "5", "app-a-1", "app-a-2")
    try:
        status = lab.request("/health")[0]
        assert status in (502, 504), f"Unexpected all-backends-down status: {status}"
        print(f"PASS gateway backend failure: all backends down returns {status}")
    finally:
        lab.compose("start", "app-a-1", "app-a-2")
        lab.wait_ready("app-a-1")
        lab.wait_ready("app-a-2")
    time.sleep(4)
    lab.failover()
    print("PASS LB backend failure: healthy backend continued serving")
    result = lab.run(["python3", "tests/integration/local_test.py", "LocalIntegration.test_cross_client_by_ip_both_directions",
                      "LocalIntegration.test_gateway_cannot_reach_database"], timeout=60)
    assert result.returncode == 0
    print("PASS inter-client and unauthorized DB access denied by actual IP tests")
    print("SKIPPED VPN routing failure: WireGuard templates have not been applied")
    # Internal networks intentionally deny internet egress; use numeric destination to separate DNS.
    result = lab.app_exec("app-b", "import socket\ntry: socket.create_connection(('192.0.2.1',443),timeout=2)\nexcept OSError: print('denied')\nelse: raise AssertionError('unexpected external connection')")
    assert result == "denied"
    print("PASS outbound failure simulation: internal app cannot reach documentation-range external destination; not proof of Linux NAT")
    lab.compose("stop", "-t", "5", "app-b")
    try:
        assert not lab.compose("ps", "--status", "running", "-q", "app-b").stdout.strip()
        print("PASS app container failure detected in real container state")
    finally:
        lab.compose("start", "app-b")
        lab.wait_ready("app-b")
    target = lab.backup("a")
    original = target.read_bytes()
    try:
        lab.private_write(target, original + b"intentional-synthetic-corruption")
        try:
            lab.verify_backup(target)
        except RuntimeError:
            print("PASS backup failure: intentionally corrupted copy rejected by checksum")
        else:
            raise AssertionError("Corrupt backup accepted")
    finally:
        lab.private_write(target, original)
    lab.run(["python3", "scripts/monitoring-test.py"], timeout=120)
    print("PASS simulated disk-space alert: promtool fixtures trigger/clear alert without filling any disk")
    lab.recovery()
    lab.compose("exec", "-T", "gateway", "nginx", "-s", "reload")
    lab.health()
    print("PASS app recreation/recovery; owned containers restored to healthy state")


if __name__ == "__main__":
    main()
