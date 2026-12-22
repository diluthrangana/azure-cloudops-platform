"""Exercise real local endpoints, routing boundaries and database permissions."""
import json
from pathlib import Path
import sys
import time
import unittest
import urllib.request

sys.path.insert(0, str(Path(__file__).resolve().parents[2] / "scripts"))
import lab


class LocalIntegration(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        lab.guard()

    def test_tls_and_app_endpoints(self):
        for path in ("/", "/health", "/ready", "/api/status", "/api/instance", "/api/database-health"):
            with self.subTest(path=path):
                code, body = lab.request(path)
                self.assertEqual(code, 200)
                self.assertNotIn(b"password", body)
        self.assertEqual(json.loads(lab.request("/api/status")[1])["client"], "client-a")

    def test_public_host_header_and_path_boundaries(self):
        for host in ("client-b.internal", "localhost", "evil.invalid", "client-a.localhost.evil.invalid"):
            self.assertEqual(lab.request("/api/status", host=host)[0], 421)
        for path in ("/client-b/api/status", "/private/api/status", "/metrics"):
            self.assertEqual(lab.request(path)[0], 404)
        self.assertEqual(lab.request("/api/records")[0], 403)
        self.assertEqual(lab.request("/api/records", method="POST", data=b'{}')[0], 403)

    def test_private_listener_from_authorized_management_path(self):
        # Prometheus has no shell client; use app-b's own front segment as the authorized test path.
        value = lab.app_exec("app-b", "import urllib.request,json; r=urllib.request.Request('http://private-gateway:8080/api/status',headers={'Host':'client-b.internal'}); print(json.load(urllib.request.urlopen(r,timeout=4))['client'])")
        self.assertEqual(value, "client-b")

    def test_database_permission_and_persistence(self):
        for service in ("app-a-1", "app-b"):
            code = """import app,secrets,psycopg
key='test_'+secrets.token_hex(6)
app.create_record(app.Record(key=key,value='synthetic'))
assert any(x['key']==key for x in app.records())
try:
    with app.connect() as c: c.execute('CREATE TABLE unauthorized (id integer)')
except psycopg.errors.InsufficientPrivilege: print('denied')
else: raise AssertionError('workload can create schema objects')
"""
            self.assertEqual(lab.app_exec(service, code), "denied")

    def test_no_database_or_private_listener_publishing(self):
        for service in ("db-a", "db-b", "app-a-1", "app-a-2", "app-b", "private-gateway"):
            info = lab.inspect(service)
            self.assertFalse(info["HostConfig"].get("PortBindings"))
            self.assertFalse(info["HostConfig"]["Privileged"])
            self.assertNotEqual(info["Config"].get("User", ""), "0")

    def test_cross_client_by_ip_both_directions(self):
        # Explicit destination IPs prevent a DNS failure from being mistaken for isolation.
        for source, target, port in (("app-a-1", "app-b", 8000), ("app-b", "app-a-1", 8000),
                                     ("app-a-1", "db-b", 5432), ("app-b", "db-a", 5432)):
            info = lab.inspect(target)
            for network in info["NetworkSettings"]["Networks"].values():
                address = network["IPAddress"]
                code = f"""import socket
try:
    socket.create_connection(({address!r},{port}),timeout=2)
except OSError: print('denied')
else: raise AssertionError('unauthorized connection succeeded')
"""
                with self.subTest(source=source, target=target):
                    self.assertEqual(lab.app_exec(source, code), "denied")

    def test_database_initiated_cross_client(self):
        address = next(iter(lab.inspect("db-b")["NetworkSettings"]["Networks"].values()))["IPAddress"]
        result = lab.compose("exec", "-T", "db-a", "pg_isready", "-h", address, "-p", "5432", "-t", "2", check=False)
        self.assertEqual(result.returncode, 2)  # no response; a rejecting PostgreSQL server is still reachable
        address = next(iter(lab.inspect("db-a")["NetworkSettings"]["Networks"].values()))["IPAddress"]
        result = lab.compose("exec", "-T", "db-b", "pg_isready", "-h", address, "-p", "5432", "-t", "2", check=False)
        self.assertEqual(result.returncode, 2)

    def test_gateway_cannot_reach_database(self):
        address = next(iter(lab.inspect("db-a")["NetworkSettings"]["Networks"].values()))["IPAddress"]
        result = lab.compose("exec", "-T", "gateway", "nc", "-z", "-w", "2", address, "5432", check=False)
        self.assertEqual(result.returncode, 1)

    def test_monitoring_reports_actual_targets(self):
        deadline = time.monotonic() + 45
        while time.monotonic() < deadline:
            with urllib.request.urlopen("http://127.0.0.1:9090/api/v1/targets", timeout=5) as response:
                targets = json.load(response)["data"]["activeTargets"]
            apps = [item for item in targets if item["labels"]["job"] == "client-apps"]
            if len(apps) == 3 and all(item["health"] == "up" for item in apps):
                return
            time.sleep(2)
        self.fail("Expected three healthy app scrape targets")

    def test_clients_cannot_access_monitoring_api(self):
        info = lab.inspect("prometheus")
        for service in ("app-a-1", "app-b"):
            for network_name, network in info["NetworkSettings"]["Networks"].items():
                address = network["IPAddress"]
                code = f"""import socket
try:
    socket.create_connection(({address!r},9090),timeout=2)
except OSError: print('denied')
else: raise AssertionError('client reached administrative monitoring API')
"""
                with self.subTest(source=service, destination_network=network_name.removeprefix(lab.PROJECT + "_")):
                    self.assertEqual(lab.app_exec(service, code), "denied")


if __name__ == "__main__":
    unittest.main(verbosity=2)
