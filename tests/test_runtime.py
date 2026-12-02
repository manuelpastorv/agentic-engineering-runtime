import json
import unittest
from pathlib import Path

from demo.runtime import validate, worker_draft


class EvidenceGateTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        fixture = json.loads(
            (Path(__file__).parents[1] / "demo" / "sample_input.json").read_text()
        )
        cls.records = fixture["records"]

    def test_unsupported_claim_is_rejected(self):
        errors = validate(worker_draft(self.records, corrected=False), self.records)
        self.assertEqual(
            errors,
            ["claim[1]: field 'operational_status' is not present in every input record"],
        )

    def test_corrected_draft_passes(self):
        self.assertEqual(validate(worker_draft(self.records, corrected=True), self.records), [])

    def test_wrong_count_is_rejected(self):
        draft = {"claims": [{"field": "id", "operator": "count", "value": 99}]}
        self.assertEqual(validate(draft, self.records), ["claim[0]: count does not match the input records"])

    def test_unknown_operator_is_rejected(self):
        draft = {"claims": [{"field": "id", "operator": "guess", "value": 2}]}
        self.assertEqual(validate(draft, self.records), ["claim[0]: unsupported operator"])


if __name__ == "__main__":
    unittest.main()
