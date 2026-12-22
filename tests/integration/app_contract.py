"""Actual HTTP contract tests in a disposable network-none application container."""
import json
import subprocess
import time
import unittest
import urllib.error
import urllib.request


class ApplicationContract(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.server = subprocess.Popen(["uvicorn", "app:app", "--host", "127.0.0.1", "--port", "8000",
                                       "--no-access-log", "--no-proxy-headers"],
                                      stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)
        for _ in range(50):
            try:
                urllib.request.urlopen("http://127.0.0.1:8000/health", timeout=1).close()
                return
            except OSError:
                time.sleep(0.1)
        cls.server.terminate()
        cls.server.wait(timeout=5)
        raise AssertionError("App server did not start")

    @classmethod
    def tearDownClass(cls):
        cls.server.terminate()
        cls.server.wait(timeout=5)

    def fetch(self, path, payload=None):
        request = urllib.request.Request("http://127.0.0.1:8000" + path,
                                         data=json.dumps(payload).encode() if payload is not None else None,
                                         headers={"Content-Type": "application/json"})
        try:
            with urllib.request.urlopen(request, timeout=5) as response:
                return response.status, response.read()
        except urllib.error.HTTPError as error:
            return error.code, error.read()

    def test_liveness_and_real_status_without_database(self):
        code, body = self.fetch("/health")
        self.assertEqual(code, 200)
        self.assertEqual(json.loads(body)["status"], "ok")
        code, body = self.fetch("/api/status")
        self.assertEqual(code, 200)
        self.assertFalse(json.loads(body)["database_ready"])
        self.assertFalse(json.loads(body)["azure_deployed"])

    def test_database_outage_is_not_masked_as_ready(self):
        for path in ("/ready", "/api/database-health", "/api/records"):
            code, body = self.fetch(path)
            self.assertEqual(code, 503)
            self.assertNotIn(b"password", body)
            self.assertNotIn(b"Traceback", body)

    def test_record_validation_before_database_access(self):
        for payload in ({"key": "bad key", "value": "x"}, {"key": "valid", "value": "x" * 201}, {}):
            self.assertEqual(self.fetch("/api/records", payload)[0], 422)
        self.assertEqual(self.fetch("/api/records", {"key": "valid", "value": "synthetic"})[0], 503)

    def test_metrics_reflect_failed_database(self):
        code, body = self.fetch("/metrics")
        self.assertEqual(code, 200)
        self.assertIn(b"acops_database_ready 0", body)
        self.assertIn(b"acops_gateway_ready -1", body)
        self.assertIn(b"acops_backup_last_attempt_success -1", body)
        self.assertIn(b"acops_http_requests_total", body)

    def test_dashboard_and_unknown_path(self):
        self.assertEqual(self.fetch("/")[0], 200)
        self.assertEqual(self.fetch("/unknown")[0], 404)


if __name__ == "__main__":
    unittest.main(verbosity=2)
