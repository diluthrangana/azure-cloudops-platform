#!/usr/bin/env python3
"""Create a private, read-only snapshot from observed local infrastructure state."""
import datetime as dt
import hashlib
import html
import json
import urllib.error
import urllib.request

import lab


def collect():
    lab.guard()
    lab.prepare()
    report = {"observed_utc": dt.datetime.now(dt.timezone.utc).isoformat(),
              "profile": "local", "azure_deployed": False, "latest_azure_deployment": None,
              "host_metrics": "unavailable: workstation collection disabled",
              "test_results": "See dated repository evidence; this snapshot does not rerun tests",
              "services": [], "clients": {}, "backups": {}}
    receipt = lab.RUNTIME / "latest-integration.json"
    if receipt.is_file() and not receipt.is_symlink():
        recorded = json.loads(receipt.read_text())
        report["test_results"] = {key: recorded[key] for key in ("command", "observed_utc", "outcome", "exit_code", "scope")}
    running = []
    for name in ("gateway", "private-gateway", "app-a-1", "app-a-2", "app-b",
                 "db-a", "db-b", "prometheus", "grafana"):
        identifiers = lab.compose("ps", "-aq", name).stdout.decode().strip()
        if not identifiers:
            report["services"].append({"service": name, "state": "absent"})
            continue
        info = json.loads(lab.run(["docker", "inspect", identifiers]).stdout)[0]
        if info["State"]["Running"]:
            running.append(identifiers)
        report["services"].append({"service": name, "state": info["State"]["Status"],
                                   "health": info["State"].get("Health", {}).get("Status", "no container probe"),
                                   "memory_limit_bytes": info["HostConfig"]["Memory"],
                                   "read_only_root": info["HostConfig"]["ReadonlyRootfs"]})
    report["container_metrics"] = []
    if running:
        measured = lab.run(["docker", "stats", "--no-stream", "--format", "{{json .}}", *running], timeout=30)
        for line in measured.stdout.decode().splitlines():
            item = json.loads(line)
            report["container_metrics"].append({"service": item["Name"].removeprefix(lab.PROJECT + "-").rsplit("-", 1)[0],
                                                 "cpu_percent": item["CPUPerc"], "memory": item["MemUsage"],
                                                 "network_io": item["NetIO"], "block_io": item["BlockIO"]})
    for name in ("app-a-1", "app-a-2", "app-b"):
        try:
            value = lab.app_exec(name, "import json,urllib.request; print(json.dumps(json.load(urllib.request.urlopen('http://127.0.0.1:8000/api/status',timeout=4))))")
            status = json.loads(value)
            report["clients"][name] = {key: status[key] for key in
                                      ("client", "instance", "database_ready", "uptime_seconds")}
        except (RuntimeError, ValueError, KeyError):
            report["clients"][name] = {"state": "unavailable"}
    try:
        report["tls_gateway_http_status"] = lab.request("/ready")[0]
    except (OSError, urllib.error.URLError):
        report["tls_gateway_http_status"] = "unavailable"
    for client in ("a", "b"):
        manifests = sorted((lab.RUNTIME / "backups").glob(f"client-{client}-*.json"))
        if not manifests:
            report["backups"][client] = {"state": "no backup observed"}
            continue
        manifest = json.loads(manifests[-1].read_text())
        payload = manifests[-1].with_suffix(".backup")
        matches = payload.is_file() and hashlib.sha256(payload.read_bytes()).hexdigest() == manifest["sha256"]
        report["backups"][client] = {"created_utc": manifest["created_utc"], "format": manifest["format"],
                                      "ciphertext_checksum_matches": matches,
                                      "restore": "See dated restore evidence; checksum is not a restore test"}
    try:
        with urllib.request.urlopen("http://127.0.0.1:9090/api/v1/targets", timeout=5) as response:
            targets = json.load(response)["data"]["activeTargets"]
        report["monitoring"] = [{"job": target["labels"].get("job"), "health": target["health"]}
                                for target in targets]
    except (OSError, ValueError, KeyError):
        report["monitoring"] = "unavailable"
    return report


def main():
    report = collect()
    content = json.dumps(report, indent=2) + "\n"
    lab.private_write(lab.RUNTIME / "operations-report.json", content)
    services = "".join("<tr><td>" + html.escape(item["service"]) + "</td><td>" +
                       html.escape(item["state"]) + "</td><td>" + html.escape(item.get("health", "unavailable")) +
                       "</td></tr>" for item in report["services"])
    cards = "".join("<article><h2>" + html.escape(name) + "</h2><strong>" +
                    ("Database ready" if state.get("database_ready") else "Database unavailable") +
                    "</strong><p>Uptime: " + html.escape(str(state.get("uptime_seconds", "unknown"))) +
                    " seconds</p></article>" for name, state in report["clients"].items())
    backups = "".join("<article><h2>Client " + html.escape(name.upper()) + " backup</h2><strong>" +
                      ("Checksum verified" if state.get("ciphertext_checksum_matches") else "Unverified") +
                      "</strong><p>" + html.escape(state.get("created_utc", "No backup observed")) +
                      "</p></article>" for name, state in report["backups"].items())
    metrics = "".join("<tr>" + "".join("<td>" + html.escape(item[key]) + "</td>" for key in
                                      ("service", "cpu_percent", "memory", "network_io")) + "</tr>"
                      for item in report["container_metrics"])
    document = """<!doctype html><html lang="en"><meta charset="utf-8">
<meta name="viewport" content="width=device-width,initial-scale=1">
<title>AzureCloudOps | Private operations snapshot</title>
<style>body{background:#101824;color:#e6edf3;font:16px system-ui;max-width:1000px;margin:3rem auto;padding:1rem}
h1{font-size:2.4rem}h2{font-size:.9rem;color:#aebbd0}p{color:#aebbd0}.cards{display:grid;grid-template-columns:repeat(auto-fit,minmax(250px,1fr));gap:1rem;margin:2rem 0}article{background:#182537;padding:1.3rem;border:1px solid #2c3d54;border-radius:10px}table{width:100%;border-collapse:collapse}td,th{text-align:left;padding:1rem;border-bottom:1px solid #2c3d54}
pre{padding:1.5rem;background:#182537;white-space:pre-wrap;overflow-wrap:anywhere}summary{cursor:pointer;padding:1rem 0}</style>
<h1>Infrastructure operations</h1><p>Private, read-only local snapshot. Azure has not been deployed.</p>
<p>Observed: OBSERVED. Refresh by running <code>make local-report</code>; this file does not poll or perform mutations.</p>
<div class="cards">CARDS</div>
<table><thead><tr><th>Service</th><th>Observed state</th><th>Container probe</th></tr></thead><tbody>ROWS</tbody></table>
<div class="cards">BACKUPS</div><p>Backup checksums validate stored ciphertext. Restore results are in the dated evidence.</p>
<h2>Observed container resource use</h2><table><thead><tr><th>Service</th><th>CPU</th><th>Memory / limit</th><th>Network I/O</th></tr></thead><tbody>METRICS</tbody></table>
<details><summary>Full observed report</summary><pre>REPORT</pre></details>
<p>No credentials, private paths, Docker identifiers or database records are included. Host metrics remain unavailable. A recorded test result is historical, not a continuously measured guarantee.</p></html>
""".replace("OBSERVED", html.escape(report["observed_utc"])).replace("ROWS", services).replace("CARDS", cards).replace("BACKUPS", backups).replace("METRICS", metrics).replace("REPORT", html.escape(content))
    lab.private_write(lab.RUNTIME / "operations-report.html", document)
    print("PASS private operations-report.html and operations-report.json refreshed from observed local state")


if __name__ == "__main__":
    main()
