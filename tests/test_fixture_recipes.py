"""Run each cookbook pipeline against a fresh copy of the shipped fixtures."""

import json
import shutil
import subprocess
import sys
import tempfile
import unittest
from pathlib import Path


ROOT = Path(__file__).resolve().parents[1]
CASES = {
    "active-contacts": (2, {"name": "Alice Smith", "email": "alice@example.com"}),
    "pending-review": (1, {"id": 102, "signup_date": "2026-02-20"}),
    "signup-cohorts": (4, {"id": "101", "signup_month": "2026-01"}),
    "email-domains": (1, {"domain": "example.com"}),
    "masked-support-export": (4, {"id": "101", "status": "ACTIVE", "email": "***MASKED***"}),
    "account-status-flags": (4, {"id": "101", "is_active":  True}),
    "order-minor-units": (3, {"order_id": 5001, "currency": "USD", "amount_cents": 14999}),
    "currency-inventory": (2, {"currency": "USD"}),
    "eur-ledger": (1, {"reference": 5003, "amount_eur": 320}),
    "nested-order-events": (3, {"order": {"id": 5001, "amount": 149.99, "currency": "USD"}, "customer": {"id": 101}}),
    "customer-order-index": (3, {"customer_id": 101, "order_id": 5001}),
    "clean-display-names": (1, {"name": "Café & Tea"}),
    "tag-catalog": (1, {"id": "ref:42", "tags": ["a", "b"]}),
    "decoded-messages": (1, {"id": "ref:42", "message": "é"}),
    "reference-ids": (1, {"id": 42}),
    "decoded-components": (1, {"id": "ref:42", "component": "a/b c+"}),
    "active-state-import": (1, {"id": "ref:42", "active":  False}),
    "tag-counts": (1, {"id": "ref:42", "tag_count": 2}),
}


class FixtureRecipesTest(unittest.TestCase):
    def test_fixture_outputs(self):
        with tempfile.TemporaryDirectory() as directory:
            work = Path(directory)
            recipes = work / "examples" / "recipes"
            shutil.copytree(ROOT / "fixtures", work / "fixtures")
            shutil.copytree(ROOT / "examples" / "recipes", recipes)
            self.assertEqual({p.stem for p in recipes.glob("*.yaml")}, set(CASES))
            for name, (count, first_record) in CASES.items():
                with self.subTest(recipe=name):
                    run = subprocess.run(
                        [sys.executable, "-m", "etl_wore", "--spec", str(recipes / (name + ".yaml"))],
                        cwd=ROOT, capture_output=True, text=True,
                    )
                    self.assertEqual(run.returncode, 0, run.stderr)
                    output = work / "output" / "recipes" / (name + ".jsonl")
                    records = [json.loads(line) for line in output.read_text(encoding="utf-8").splitlines()]
                    self.assertEqual(len(records), count)
                    self.assertEqual(records[0], first_record)
