#!/usr/bin/env python3
"""Stop only owned gateway listeners and verify actual scoped alert recovery."""
import lab


def main():
    lab.guard()
    for service in ("app-a-1", "app-a-2", "app-b"):
        assert lab.app_exec(service, "import app; print(app.gateway_ready())") == "True", service
    for gateway, unaffected in (("gateway", "app-b"), ("private-gateway", "app-a-1")):
        lab.compose("stop", "-t", "5", gateway)
        try:
            lab.wait_alert("GatewayUnavailable")
            assert lab.app_exec(unaffected, "import app; print(app.gateway_ready())") == "True"
            print(f"PASS actual {gateway} outage fires GatewayUnavailable; other client gateway remains reachable", flush=True)
        finally:
            lab.compose("start", gateway)
        lab.wait_alert("GatewayUnavailable", False)
        print(f"PASS {gateway} restored and actual gateway alert cleared", flush=True)
    lab.health()


if __name__ == "__main__":
    main()
