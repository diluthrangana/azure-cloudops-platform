import copy
import importlib.util
import json
from pathlib import Path
import unittest

ROOT = Path(__file__).resolve().parents[2]
spec = importlib.util.spec_from_file_location("onboard", ROOT / "scripts/onboard-client.py")
onboard = importlib.util.module_from_spec(spec)
spec.loader.exec_module(onboard)


class Onboarding(unittest.TestCase):
    def setUp(self):
        self.document = json.loads((ROOT / "infrastructure/clients/clients.example.json").read_text())

    def test_valid_clients(self):
        self.assertEqual(len(onboard.validate(self.document)), 2)

    def test_reject_invalid_boundaries(self):
        mutations = [
            ("vnet_cidr", "10.0.0.0/16"), ("vnet_cidr", "10.2.0.0/16"),
            ("app_cidr", "10.3.1.0/24"), ("app_cidr", "10.1.2.0/24"),
            ("db_cidr", "10.1.2.4/24"), ("app_count", 3), ("app_count", True),
            ("public", "true"), ("vnet_cidr", "::/64"),
        ]
        for field, value in mutations:
            document = copy.deepcopy(self.document)
            document["clients"]["client-a"][field] = value
            with self.subTest(field=field, value=value), self.assertRaises(ValueError):
                onboard.validate(document)

    def test_unknown_profile_and_secret_fields_rejected(self):
        self.document["profile"] = "azure-native"
        with self.assertRaises(ValueError):
            onboard.validate(self.document)
        self.document["profile"] = "local"
        self.document["clients"]["client-a"]["password"] = "not-a-real-password"
        with self.assertRaises(ValueError):
            onboard.validate(self.document)


if __name__ == "__main__":
    unittest.main()
