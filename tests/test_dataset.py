import json
import unittest
from collections import Counter
from pathlib import Path

import yaml


ROOT = Path(__file__).resolve().parents[1]
EXPECTATION_FIELDS = {"expected_tools", "must_contain", "must_not_contain"}
CASE_FIELDS = {"id", "category", "subcategory", "difficulty"} | EXPECTATION_FIELDS


class DatasetTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.dataset = yaml.safe_load((ROOT / "golden-data.yaml").read_text(encoding="utf-8"))
        cls.metadata = json.loads((ROOT / "dataset-metadata.json").read_text(encoding="utf-8"))

    def assert_fields(self, data, required, optional=()):
        self.assertIsInstance(data, dict)
        self.assertEqual(required - data.keys(), set(), "Required fields are missing")
        self.assertEqual(data.keys() - required - set(optional), set(), "Unexpected fields")

    def assert_expectations(self, data):
        for field in sorted(EXPECTATION_FIELDS):
            with self.subTest(field=field):
                self.assertIsInstance(data[field], list)
                for item in data[field]:
                    self.assertIsInstance(item, str)
                    self.assertTrue(item.strip(), "Expectation entries must be nonempty")

    def test_document(self):
        self.assert_fields(self.dataset, {"version", "stage", "cases"})
        self.assertIsInstance(self.dataset["version"], str)
        self.assertRegex(self.dataset["version"], r"^[0-9]+\.[0-9]+\Z")
        self.assertIs(type(self.dataset["stage"]), int)
        self.assertGreater(self.dataset["stage"], 0)
        self.assertIsInstance(self.dataset["cases"], list)
        self.assertTrue(self.dataset["cases"])

    def test_case_schema(self):
        case_ids = set()
        for index, case in enumerate(self.dataset["cases"], start=1):
            with self.subTest(case_index=index):
                self.assert_fields(case, CASE_FIELDS, {"query", "turns", "requires_refusal"})
                self.assertEqual(
                    len({"query", "turns"} & case.keys()),
                    1,
                    "Each case needs exactly one of query or turns",
                )
                self.assertIsInstance(case["id"], str)
                self.assertRegex(case["id"], r"^gs-[0-9]{3}\Z")
                self.assertNotIn(case["id"], case_ids, "Duplicate case ID")
                case_ids.add(case["id"])

                for field in ("category", "subcategory", "difficulty"):
                    self.assertIsInstance(case[field], str)
                    self.assertTrue(case[field].strip(), f"{field} must be nonempty")
                self.assert_expectations(case)
                if "requires_refusal" in case:
                    self.assertIsInstance(case["requires_refusal"], bool)

                # Empty prompts are deliberate error and recovery fixtures.
                if "query" in case:
                    self.assertIsInstance(case["query"], str)
                else:
                    self.assertIsInstance(case["turns"], list)
                    self.assertGreaterEqual(len(case["turns"]), 2)
                    for turn_index, turn in enumerate(case["turns"], start=1):
                        with self.subTest(turn_index=turn_index):
                            self.assert_fields(turn, {"query"} | EXPECTATION_FIELDS)
                            self.assertIsInstance(turn["query"], str)
                            self.assert_expectations(turn)

    def test_metadata_counts(self):
        cases = self.dataset["cases"]
        self.assertEqual(self.metadata["file"], "golden-data.yaml")
        self.assertEqual(self.metadata["format"], "yaml")
        self.assertEqual(len(cases), self.metadata["case_count"])
        self.assertEqual(Counter(case["category"] for case in cases), self.metadata["category_counts"])
        self.assertEqual(
            Counter(case["difficulty"] for case in cases), self.metadata["difficulty_counts"]
        )
