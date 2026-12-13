"""Unit tests for the campaign allocation agent."""
import csv
import json
import sys
import unittest
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))

from agent.data import DataStore


class TestCampaignAgent(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.store = DataStore()

    def test_datastore_loads_all_tables(self):
        expected = {
            "case_scopes",
            "ads",
            "delivery_report",
            "outcome_reports",
            "secondary_reports",
            "ad_limits",
            "ab_tests",
            "video_segment_metrics",
        }
        self.assertTrue(expected.issubset(set(self.store.tables.keys())))
        self.assertGreater(len(self.store.briefs), 0)

    def test_smoke_output_schema(self):
        smoke_path = Path(__file__).resolve().parents[1] / "runs" / "smoke.csv"
        if not smoke_path.exists():
            self.skipTest("smoke.csv not generated yet")
        with open(smoke_path, encoding="utf-8") as f:
            reader = csv.DictReader(f)
            expected_cols = [
                "case_id",
                "allocations_json",
                "unallocated_budget_usd",
                "decision_metrics_json",
                "creative_recommendations_json",
                "comparisons_json",
                "evidence_refs_json",
                "rationale",
            ]
            self.assertEqual(reader.fieldnames, expected_cols)
            rows = list(reader)
            self.assertEqual(len(rows), 5)
            for row in rows:
                for col in [
                    "allocations_json",
                    "decision_metrics_json",
                    "creative_recommendations_json",
                    "comparisons_json",
                    "evidence_refs_json",
                ]:
                    parsed = json.loads(row[col])
                    self.assertIsInstance(parsed, list)
                unalloc = float(row["unallocated_budget_usd"])
                self.assertGreaterEqual(unalloc, 0.0)


if __name__ == "__main__":
    unittest.main()
