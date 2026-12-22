import os
from pathlib import Path
import subprocess
import sys
import unittest

ROOT = Path(__file__).resolve().parents[2]


class LocalGuards(unittest.TestCase):
    def test_remote_docker_refused_before_connection(self):
        environment = {**os.environ, "DOCKER_HOST": "tcp://192.0.2.1:2375"}
        environment.pop("DOCKER_CONTEXT", None)
        result = subprocess.run([sys.executable, str(ROOT / "scripts/lab.py"), "status"],
                                env=environment, capture_output=True, timeout=5)
        self.assertEqual(result.returncode, 1)
        self.assertIn(b"Remote Docker endpoint refused", result.stderr)

    def test_cloud_mutations_refused_without_cli(self):
        for operation in ("start", "restart", "deallocate", "resize", "recreate", "plan", "deploy", "cleanup"):
            with self.subTest(operation=operation):
                result = subprocess.run([sys.executable, str(ROOT / "scripts/azure-operations.py"), operation],
                                        env={**os.environ, "PATH": "/nonexistent"}, capture_output=True, timeout=5)
                self.assertEqual(result.returncode, 2)
                self.assertIn(b"No Azure command ran", result.stderr)
