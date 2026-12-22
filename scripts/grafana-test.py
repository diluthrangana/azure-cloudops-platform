#!/usr/bin/env python3
"""Verify authenticated Grafana provisioning without exposing credentials."""
import base64
import json
import urllib.error
import urllib.request

import lab


def main():
    lab.guard()
    password = (lab.RUNTIME / "secrets/grafana-password").read_text().strip()
    authorization = "Basic " + base64.b64encode(("operator:" + password).encode()).decode()

    def get(path, authenticated=True):
        headers = {"Authorization": authorization} if authenticated else {}
        request = urllib.request.Request("http://127.0.0.1:3000" + path, headers=headers)
        with urllib.request.urlopen(request, timeout=10) as response:
            return json.load(response)

    try:
        get("/api/search", authenticated=False)
    except urllib.error.HTTPError as error:
        assert error.code == 401, "Unexpected unauthenticated status"
    else:
        raise AssertionError("Unauthenticated dashboard search accepted")
    expected = json.loads((lab.ROOT / "monitoring/grafana/dashboards/local.json").read_text())
    actual = get("/api/dashboards/uid/" + expected["uid"])["dashboard"]
    assert actual["title"] == expected["title"]
    assert len(actual["panels"]) == len(expected["panels"])
    health = get("/api/datasources/uid/local-prometheus/health")
    assert health.get("status") == "OK", "Provisioned datasource did not report healthy"
    print(f"PASS Grafana rejects anonymous API access; authenticated dashboard has {len(actual['panels'])} provisioned panels")
    print("PASS Grafana datasource successfully queries the private Prometheus API")


if __name__ == "__main__":
    main()
