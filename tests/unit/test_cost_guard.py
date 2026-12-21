import datetime as dt
import importlib.util
from pathlib import Path
import unittest

spec = importlib.util.spec_from_file_location("azure_ops", Path(__file__).resolve().parents[2] / "scripts/azure-operations.py")
ops = importlib.util.module_from_spec(spec)
spec.loader.exec_module(ops)


class CostGuard(unittest.TestCase):
    def test_missing_or_stale_coverage_rejected(self):
        with self.assertRaises(ValueError):
            ops.cost_report({})
        with self.assertRaises(ValueError):
            ops.cost_report({"verified_utc": "2020-01-01T00:00:00+00:00", "expiry_utc": "2020-01-02T00:00:00+00:00",
                             "spending_protection": "unknown", "credit_usd": 0, "items": []})

    def test_budget_alone_never_authorizes(self):
        now = dt.datetime.now(dt.timezone.utc)
        with self.assertRaises(ValueError):
            ops.cost_report({"verified_utc": now.isoformat(), "expiry_utc": (now + dt.timedelta(days=1)).isoformat(),
                             "spending_protection": "budget-alert", "credit_usd": 1000, "items": []})
